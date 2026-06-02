from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.ext.asyncio import AsyncSession

from flash_sale_app.api.redis.stock import release_stock, reserve_stock
from flash_sale_app.api.schemas import CheckoutRequest, CheckoutResponse
from flash_sale_app.api.sql.models import InventoryLog, Order, Product


class OutOfStockError(Exception):
    pass


class ProductNotFoundError(Exception):
    pass


class DuplicateCheckoutInProgressError(Exception):
    pass


async def checkout(session: AsyncSession, redis, payload: CheckoutRequest) -> CheckoutResponse:
    reserve_status, cached_remaining = await reserve_stock(
        redis,
        payload.product_id,
        payload.quantity,
        payload.idempotency_key,
    )
    if reserve_status == 0:
        raise OutOfStockError(f'Only {cached_remaining} units remain in cache.')

    try:
        async with session.begin():
            existing_order = await session.scalar(
                select(Order).where(Order.idempotency_key == payload.idempotency_key)
            )
            if existing_order is not None:
                product = await session.get(Product, existing_order.product_id)
                return CheckoutResponse(
                    order_id=existing_order.id,
                    product_id=existing_order.product_id,
                    quantity=existing_order.quantity,
                    status=existing_order.status,
                    remaining_stock=product.stock if product else cached_remaining,
                )
            if reserve_status == 2:
                raise DuplicateCheckoutInProgressError('Checkout is already being processed.')

            product = await session.scalar(
                select(Product)
                .where(Product.id == payload.product_id)
                .with_for_update()
            )
            if product is None:
                raise ProductNotFoundError('Product does not exist.')
            if product.stock < payload.quantity:
                raise OutOfStockError(f'Only {product.stock} units remain in database.')

            unit_price_cents = product.flash_price_cents or product.price_cents
            product.stock -= payload.quantity
            product.version += 1
            order = Order(
                product_id=product.id,
                quantity=payload.quantity,
                customer_email=payload.customer_email,
                idempotency_key=payload.idempotency_key,
                status='confirmed',
                total_price_cents=unit_price_cents * payload.quantity,
            )
            session.add(
                InventoryLog(
                    product_id=product.id,
                    change_amount=-payload.quantity,
                    reason='purchase',
                )
            )
            session.add(order)

        return CheckoutResponse(
            order_id=order.id,
            product_id=payload.product_id,
            quantity=payload.quantity,
            status=order.status,
            remaining_stock=product.stock,
        )
    except DuplicateCheckoutInProgressError:
        await session.rollback()
        raise
    except (IntegrityError, OutOfStockError, ProductNotFoundError):
        await session.rollback()
        await release_stock(redis, payload.product_id, payload.idempotency_key)
        raise
