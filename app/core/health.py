from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncEngine

from app.infrastructure.database.sqlalchemy import get_engine


async def check_db_async() -> bool:
    engine: AsyncEngine = get_engine()
    try:
        async with engine.connect() as conn:
            result = await conn.execute(text("SELECT 1"))
            val = result.scalar_one_or_none()
            return val == 1
    except Exception:
        return False