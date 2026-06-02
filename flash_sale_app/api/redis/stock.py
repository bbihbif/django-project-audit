from redis.asyncio import Redis

from flash_sale_app.api.config import settings


RESERVE_STOCK_LUA = """
local stock_key = KEYS[1]
local reservation_key = KEYS[2]
local quantity = tonumber(ARGV[1])
local ttl = tonumber(ARGV[2])

if redis.call("EXISTS", reservation_key) == 1 then
    return {2, tonumber(redis.call("GET", stock_key) or "0")}
end

local current_stock = tonumber(redis.call("GET", stock_key) or "-1")
if current_stock < quantity then
    return {0, current_stock}
end

local remaining = redis.call("DECRBY", stock_key, quantity)
redis.call("SET", reservation_key, quantity, "EX", ttl)
return {1, remaining}
"""

RELEASE_STOCK_LUA = """
local stock_key = KEYS[1]
local reservation_key = KEYS[2]

local quantity = tonumber(redis.call("GET", reservation_key) or "0")
if quantity <= 0 then
    return tonumber(redis.call("GET", stock_key) or "0")
end

redis.call("INCRBY", stock_key, quantity)
redis.call("DEL", reservation_key)
return tonumber(redis.call("GET", stock_key) or "0")
"""


def stock_key(product_id: int) -> str:
    return f'flash-sale:product:{product_id}:stock'


def reservation_key(idempotency_key: str) -> str:
    return f'flash-sale:reservation:{idempotency_key}'


async def get_redis() -> Redis:
    return Redis.from_url(settings.redis_url, decode_responses=True)


async def seed_stock(redis: Redis, product_id: int, stock: int) -> None:
    await redis.set(stock_key(product_id), stock)


async def set_stock(redis: Redis, product_id: int, stock: int) -> int:
    await redis.set(stock_key(product_id), stock)
    return stock


async def reserve_stock(redis: Redis, product_id: int, quantity: int, idempotency_key: str) -> tuple[int, int]:
    result = await redis.eval(
        RESERVE_STOCK_LUA,
        2,
        stock_key(product_id),
        reservation_key(idempotency_key),
        quantity,
        settings.reservation_ttl_seconds,
    )
    return int(result[0]), int(result[1])


async def release_stock(redis: Redis, product_id: int, idempotency_key: str) -> int:
    result = await redis.eval(
        RELEASE_STOCK_LUA,
        2,
        stock_key(product_id),
        reservation_key(idempotency_key),
    )
    return int(result)
