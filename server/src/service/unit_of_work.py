from __future__ import annotations

import abc
import os
from typing import Annotated

from dotenv import load_dotenv
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from sqlalchemy.pool import NullPool

from src.repository import base_repository

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL environment variable is not set.")


class AbstractUnitOfWork(abc.ABC):
    matches: base_repository.MatchRepository

    async def __aenter__(self) -> AbstractUnitOfWork:
        return self

    async def __aexit__(self, *args):
        await self.rollback()
        pass

    async def commit(self):
        await self._commit()

    async def flush(self):
        raise NotImplementedError

    @abc.abstractmethod
    async def _commit(self):
        raise NotImplementedError

    @abc.abstractmethod
    async def rollback(self):
        raise NotImplementedError


engine = create_async_engine(
    DATABASE_URL,
    poolclass=NullPool,
    echo=False,
    # pool_size=10,
    # pool_pre_ping=True,
    # max_overflow=5,
    # pool_recycle=600,
    # pool_use_lifo=True,
    connect_args={
        "server_settings": {
            "application_name": "battleship",
            "TimeZone": "UTC",
        },
        "command_timeout": 60,
        "timeout": 10,
    },
)


DEFAULT_SESSION_FACTORY = async_sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
)


class SqlAlchemyUnitOfWork(AbstractUnitOfWork):
    def __init__(self, session_factory=DEFAULT_SESSION_FACTORY):
        self.session_factory = session_factory

    async def __aenter__(self):
        self.session: AsyncSession = self.session_factory()
        self.matches = base_repository.MatchRepository(self.session)

        return await super().__aenter__()

    async def __aexit__(self, *args):
        await super().__aexit__(*args)
        await self.session.close()

    async def _commit(self):
        await self.session.commit()

    async def rollback(self):
        await self.session.rollback()

    async def flush(self):
        await self.session.flush()


def get_uow() -> AbstractUnitOfWork:
    """Dependency that provides a Unit of Work instance."""
    return SqlAlchemyUnitOfWork()


UoWDep = Annotated[AbstractUnitOfWork, Depends(get_uow)]
