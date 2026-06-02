import asyncio
import time
from uuid import uuid4

import httpx


API_URL = 'http://127.0.0.1:8001'
REQUESTS = 1500
CONCURRENCY = 150


async def buy_one(client: httpx.AsyncClient, product_id: int, index: int) -> int:
    response = await client.post(
        f'{API_URL}/checkout',
        json={
            'product_id': product_id,
            'quantity': 1,
            'customer_email': f'buyer-{index}@example.com',
            'idempotency_key': f'load-test-{uuid4()}',
        },
    )
    return response.status_code


async def main() -> None:
    async with httpx.AsyncClient(timeout=20) as client:
        product = await client.post(
            f'{API_URL}/products',
            json={
                'sku': f'LIMITED-{uuid4().hex[:8]}',
                'name': 'Limited Release Product',
                'stock': 1000,
                'price_cents': 2500,
            },
        )
        product.raise_for_status()
        product_id = product.json()['id']

        semaphore = asyncio.Semaphore(CONCURRENCY)

        async def guarded_buy(index: int) -> int:
            async with semaphore:
                return await buy_one(client, product_id, index)

        started = time.perf_counter()
        statuses = await asyncio.gather(*(guarded_buy(index) for index in range(REQUESTS)))
        elapsed = time.perf_counter() - started

    confirmed = statuses.count(201)
    rejected = statuses.count(409)
    print(f'{REQUESTS} requests in {elapsed:.2f}s ({REQUESTS / elapsed:.0f} requests/sec)')
    print(f'confirmed={confirmed} rejected={rejected} other={REQUESTS - confirmed - rejected}')


if __name__ == '__main__':
    asyncio.run(main())
