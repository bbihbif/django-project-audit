import asyncio

from flash_sale_app.api.schemas import CheckoutRequest, CheckoutResponse, DemoRushResponse, ProductRead


class DemoInventoryStore:
    def __init__(self) -> None:
        self._lock = asyncio.Lock()
        self._product_id = 1
        self._sku = 'FLASH-001'
        self._name = 'Limited Flash Sale Item'
        self._price_cents = 25000
        self._stock = 10
        self._orders: dict[str, CheckoutResponse] = {}
        self._next_order_id = 1

    async def reset(self, stock: int = 10) -> ProductRead:
        async with self._lock:
            self._stock = stock
            self._orders = {}
            self._next_order_id = 1
            return await self.product()

    async def product(self) -> ProductRead:
        return ProductRead(
            id=self._product_id,
            sku=self._sku,
            name=self._name,
            stock=self._stock,
            price_cents=self._price_cents,
        )

    async def checkout(self, payload: CheckoutRequest) -> CheckoutResponse:
        async with self._lock:
            existing_order = self._orders.get(payload.idempotency_key)
            if existing_order is not None:
                return existing_order

            if payload.product_id != self._product_id:
                raise KeyError('Product not found.')
            if self._stock < payload.quantity:
                raise ValueError(f'Only {self._stock} units remain.')

            self._stock -= payload.quantity
            order = CheckoutResponse(
                order_id=self._next_order_id,
                product_id=payload.product_id,
                quantity=payload.quantity,
                status='confirmed',
                remaining_stock=self._stock,
            )
            self._orders[payload.idempotency_key] = order
            self._next_order_id += 1
            return order

    async def rush(self, buyers: int, stock: int) -> DemoRushResponse:
        await self.reset(stock)

        async def buy(index: int) -> bool:
            try:
                await self.checkout(
                    CheckoutRequest(
                        product_id=self._product_id,
                        quantity=1,
                        customer_email=f'buyer-{index}@example.com',
                        idempotency_key=f'demo-rush-{index}',
                    )
                )
                return True
            except ValueError:
                return False

        results = await asyncio.gather(*(buy(index) for index in range(1, buyers + 1)))
        confirmed = results.count(True)
        rejected = results.count(False)
        return DemoRushResponse(
            buyers=buyers,
            starting_stock=stock,
            confirmed=confirmed,
            rejected=rejected,
            remaining_stock=self._stock,
        )


demo_store = DemoInventoryStore()
