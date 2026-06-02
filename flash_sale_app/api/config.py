from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    app_name: str = 'Flash Sale Checkout API'
    database_url: str = 'postgresql+asyncpg://postgres:postgres@localhost:5432/flash_sale'
    redis_url: str = 'redis://localhost:6379/0'
    reservation_ttl_seconds: int = 120

    model_config = SettingsConfigDict(env_prefix='FLASH_SALE_')


settings = Settings()
