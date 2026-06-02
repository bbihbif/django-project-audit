from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import Depends, FastAPI, HTTPException, WebSocket, WebSocketDisconnect, status
from redis.asyncio import Redis
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession
from starlette.staticfiles import StaticFiles

from flash_sale_app.api.demo import demo_store
from flash_sale_app.api.redis.stock import get_redis, seed_stock, set_stock
from flash_sale_app.api.schemas import (
    CheckoutRequest,
    CheckoutResponse,
    DemoResetRequest,
    DemoRushRequest,
    DemoRushResponse,
    InventoryLogRead,
    OrderRead,
    ProductCreate,
    ProductRead,
    ProductUpdate,
    StockResponse,
    StockUpdate,
)
from flash_sale_app.api.services.checkout import (
    DuplicateCheckoutInProgressError,
    OutOfStockError,
    ProductNotFoundError,
    checkout,
)
from flash_sale_app.api.sql.database import get_session
from flash_sale_app.api.sql.init_db import create_tables
from flash_sale_app.api.sql.models import InventoryLog, Order, Product
from flash_sale_app.api.web import index_page


class InventoryConnectionManager:
    def __init__(self) -> None:
        self.active_connections: set[WebSocket] = set()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self.active_connections.add(websocket)

    def disconnect(self, websocket: WebSocket) -> None:
        self.active_connections.discard(websocket)

    async def broadcast(self, event: dict) -> None:
        dead_connections: list[WebSocket] = []
        for websocket in self.active_connections:
            try:
                await websocket.send_json(event)
            except RuntimeError:
                dead_connections.append(websocket)
        for websocket in dead_connections:
            self.disconnect(websocket)


inventory_events = InventoryConnectionManager()


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        await create_tables()
        app.state.database_ready = True
    except Exception as exc:
        app.state.database_ready = False
        app.state.startup_error = str(exc)
    yield


app = FastAPI(
    title='High-Performance Flash-Sale & Inventory API',
    version='1.0.0',
    lifespan=lifespan,
)
app.mount('/ui', StaticFiles(directory=Path(__file__).resolve().parent / 'ui'), name='ui')


async def redis_dependency():
    redis = await get_redis()
    try:
        yield redis
    finally:
        await redis.aclose()


@app.get('/', include_in_schema=False)
async def website():
    return index_page()


@app.get('/health')
async def health():
    return {
        'status': 'ok',
        'database_ready': getattr(app.state, 'database_ready', False),
        'startup_error': getattr(app.state, 'startup_error', ''),
    }


async def create_product_record(
    payload: ProductCreate,
    session: AsyncSession,
    redis: Redis,
) -> Product:
    product = Product(
        sku=payload.sku,
        name=payload.name,
        stock=payload.stock,
        price_cents=payload.price_cents,
        flash_price_cents=payload.flash_price_cents,
        image_url=payload.image_url,
        sale_start=payload.sale_start,
        sale_end=payload.sale_end,
    )
    session.add(product)
    try:
        await session.commit()
        await session.refresh(product)
    except IntegrityError as exc:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail='Product SKU already exists.') from exc

    await seed_stock(redis, product.id, product.stock)
    await inventory_events.broadcast(
        {
            'type': 'product_created',
            'product_id': product.id,
            'stock': product.stock,
            'product': ProductRead.model_validate(product).model_dump(mode='json'),
        }
    )
    return product


@app.get('/products', response_model=list[ProductRead])
async def list_products(session: AsyncSession = Depends(get_session)):
    result = await session.scalars(select(Product).order_by(Product.id))
    return list(result)


@app.post('/products', response_model=ProductRead, status_code=status.HTTP_201_CREATED)
async def create_product(
    payload: ProductCreate,
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(redis_dependency),
):
    return await create_product_record(payload, session, redis)


@app.get('/products/{product_id}', response_model=ProductRead)
async def get_product(product_id: int, session: AsyncSession = Depends(get_session)):
    product = await session.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Product not found.')
    return product


@app.get('/products/{product_id}/stock', response_model=StockResponse)
async def get_stock(product_id: int, session: AsyncSession = Depends(get_session)):
    product = await session.scalar(select(Product).where(Product.id == product_id))
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Product not found.')
    return StockResponse(product_id=product.id, stock=product.stock)


@app.get('/flash-sales', response_model=list[ProductRead])
async def list_flash_sales(session: AsyncSession = Depends(get_session)):
    result = await session.scalars(
        select(Product)
        .where((Product.flash_price_cents.is_not(None)) | (Product.sale_start.is_not(None)) | (Product.sale_end.is_not(None)))
        .order_by(Product.id)
    )
    return list(result)


@app.post('/admin/products', response_model=ProductRead, status_code=status.HTTP_201_CREATED, tags=['admin'])
async def admin_create_product(
    payload: ProductCreate,
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(redis_dependency),
):
    return await create_product_record(payload, session, redis)


@app.patch('/admin/products/{product_id}', response_model=ProductRead, tags=['admin'])
async def admin_update_product(
    product_id: int,
    payload: ProductUpdate,
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(redis_dependency),
):
    product = await session.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Product not found.')

    for field, value in payload.model_dump(exclude_unset=True).items():
        setattr(product, field, value)
    product.version += 1
    try:
        await session.commit()
        await session.refresh(product)
    except IntegrityError as exc:
        await session.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail='Product SKU already exists.') from exc

    await seed_stock(redis, product.id, product.stock)
    await inventory_events.broadcast(
        {
            'type': 'product_updated',
            'product_id': product.id,
            'stock': product.stock,
            'product': ProductRead.model_validate(product).model_dump(mode='json'),
        }
    )
    return product


@app.patch('/admin/products/{product_id}/stock', response_model=StockResponse, tags=['admin'])
async def admin_update_stock(
    product_id: int,
    payload: StockUpdate,
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(redis_dependency),
):
    async with session.begin():
        product = await session.scalar(select(Product).where(Product.id == product_id).with_for_update())
        if product is None:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Product not found.')
        previous_stock = product.stock
        product.stock = payload.stock
        product.version += 1
        session.add(
            InventoryLog(
                product_id=product.id,
                change_amount=payload.stock - previous_stock,
                reason=payload.reason,
            )
        )

    await set_stock(redis, product.id, product.stock)
    event_type = 'sold_out' if product.stock == 0 else 'stock_updated'
    await inventory_events.broadcast(
        {
            'type': event_type,
            'product_id': product.id,
            'stock': product.stock,
            'change_amount': product.stock - previous_stock,
            'reason': payload.reason,
        }
    )
    return StockResponse(product_id=product.id, stock=product.stock)


@app.delete('/admin/products/{product_id}', status_code=status.HTTP_204_NO_CONTENT, tags=['admin'])
async def admin_delete_product(
    product_id: int,
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(redis_dependency),
):
    product = await session.get(Product, product_id)
    if product is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Product not found.')
    await session.delete(product)
    await session.commit()
    await redis.delete(f'flash-sale:product:{product_id}:stock')
    await inventory_events.broadcast({'type': 'product_deleted', 'product_id': product_id})


@app.get('/admin/orders', response_model=list[OrderRead], tags=['admin'])
async def admin_list_orders(session: AsyncSession = Depends(get_session)):
    result = await session.scalars(select(Order).order_by(Order.id.desc()).limit(100))
    return list(result)


@app.get('/admin/inventory', tags=['admin'])
async def admin_inventory_summary(session: AsyncSession = Depends(get_session)):
    total_stock = await session.scalar(select(func.coalesce(func.sum(Product.stock), 0)))
    product_count = await session.scalar(select(func.count(Product.id)))
    order_count = await session.scalar(select(func.count(Order.id)))
    return {
        'product_count': product_count,
        'order_count': order_count,
        'total_stock': total_stock,
    }


@app.get('/admin/inventory-logs', response_model=list[InventoryLogRead], tags=['admin'])
async def admin_inventory_logs(session: AsyncSession = Depends(get_session)):
    result = await session.scalars(select(InventoryLog).order_by(InventoryLog.id.desc()).limit(100))
    return list(result)


@app.get('/demo/product', response_model=ProductRead, tags=['website demo'])
async def demo_product():
    return await demo_store.product()


@app.post('/demo/reset', response_model=ProductRead, tags=['website demo'])
async def demo_reset(payload: DemoResetRequest):
    return await demo_store.reset(payload.stock)


@app.post('/demo/checkout', response_model=CheckoutResponse, status_code=status.HTTP_201_CREATED, tags=['website demo'])
async def demo_checkout(payload: CheckoutRequest):
    try:
        return await demo_store.checkout(payload)
    except KeyError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@app.post('/demo/rush', response_model=DemoRushResponse, tags=['website demo'])
async def demo_rush(payload: DemoRushRequest):
    return await demo_store.rush(payload.buyers, payload.stock)


@app.post('/checkout', response_model=CheckoutResponse, status_code=status.HTTP_201_CREATED)
async def checkout_endpoint(
    payload: CheckoutRequest,
    session: AsyncSession = Depends(get_session),
    redis: Redis = Depends(redis_dependency),
):
    try:
        response = await checkout(session, redis, payload)
        await inventory_events.broadcast(
            {
                'type': 'stock_updated' if response.remaining_stock > 0 else 'sold_out',
                'product_id': response.product_id,
                'stock': response.remaining_stock,
                'change_amount': -response.quantity,
                'reason': 'purchase',
                'order_id': response.order_id,
            }
        )
        return response
    except ProductNotFoundError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    except DuplicateCheckoutInProgressError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    except OutOfStockError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc


@app.websocket('/ws/inventory')
async def websocket_inventory(websocket: WebSocket):
    await inventory_events.connect(websocket)
    try:
        await websocket.send_json({'type': 'connected', 'channel': 'inventory'})
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        inventory_events.disconnect(websocket)
