"""
Async SQLAlchemy engine + session factory for SQLite via aiosqlite.

Usage in routes:
    async with get_db() as db:
        db.add(obj)
        await db.commit()

Or via FastAPI dependency:
    db: AsyncSession = Depends(get_db_dep)
"""
from __future__ import annotations

from contextlib import asynccontextmanager
from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.config import get_settings

settings = get_settings()

# create_async_engine uses aiosqlite driver for SQLite
# check_same_thread=False is handled automatically by aiosqlite
engine = create_async_engine(
    settings.database_url,
    echo=False,          # set True to log all SQL statements
    future=True,
    connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {},
)

AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)


class Base(DeclarativeBase):
    """Shared declarative base for all ORM models."""
    pass


async def init_db() -> None:
    """Create all tables that do not yet exist (runs at startup)."""
    async with engine.begin() as conn:
        # Import models so SQLAlchemy knows about them before create_all
        from app import models  # noqa: F401
        await conn.run_sync(Base.metadata.create_all)


@asynccontextmanager
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Context-manager style session (useful outside FastAPI DI)."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise


async def get_db_dep() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency that yields an AsyncSession per request."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
