from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import create_async_engine
from sqlmodel.ext.asyncio.session import AsyncSession

from src.auth.models import *
from src.core.config import settings

engine = create_async_engine(settings.database_url, echo=True, future=True)


async def get_session() -> AsyncGenerator[AsyncSession]:
    """Get a database session.

    Yields:
        AsyncSession: database session
    """
    async with AsyncSession(engine) as session:
        try:
            yield session
        except Exception:
            await session.rollback()
            raise
