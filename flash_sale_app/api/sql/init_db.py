from flash_sale_app.api.sql.database import engine
from flash_sale_app.api.sql.models import Base


async def create_tables() -> None:
    async with engine.begin() as connection:
        await connection.run_sync(Base.metadata.create_all)
