import os
import logging
from typing import AsyncGenerator, TypeAlias
from contextlib import asynccontextmanager

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base

logger = logging.getLogger(__name__)

DATABASE_URL = os.environ.get("DATABASE_URL")

Base = declarative_base()

try:
    engine = create_async_engine(
        DATABASE_URL,
        echo=False,  # Set to True to see all SQL queries in logs
        pool_size=3,
        pool_pre_ping=True,
        max_overflow=5,
        pool_recycle=1800,
    )
    logger.info("SQLAlchemy Async Engine created successfully.")
except Exception as e:
    logger.error(f"Failed to create SQLAlchemy Async Engine: {e}")
    raise

AsyncSessionFactory = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    autoflush=False,
    expire_on_commit=False,
)

DBSession: TypeAlias = AsyncSession


@asynccontextmanager
async def get_session_context() -> AsyncGenerator[DBSession, None]:
    """
    Provides a database session using async context management.

    This ensures the session is acquired, committed on successful yield,
    rolled back on error, and always closed cleanly when the context is exited.
    """
    session = AsyncSessionFactory()
    logger.debug("Database session acquired.")
    try:
        yield session
        # Commit implicitly handles successful operation from the endpoint
        await session.commit()
        logger.debug("Database session committed.")
    except Exception as e:
        logger.error(f"Session error detected, rolling back: {e}")
        await session.rollback()
        raise
    finally:
        # Guarantees the connection is returned to the pool, whether commit or rollback occurred
        await session.close()
        logger.debug("Database session closed.")


async def get_session() -> AsyncGenerator[DBSession, None]:
    """FastAPI dependency to provide a database session."""
    async with get_session_context() as session:
        yield session
