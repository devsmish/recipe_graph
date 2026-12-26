"""Shared async database engine and session factory.

Centralized here so the running app (main.py) and one-off scripts (seed.py) use the
same engine configuration instead of each creating its own connection pool.
"""

from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from config import settings

DATABASE_URL = settings.database_url

engine = create_async_engine(DATABASE_URL, echo=False)
async_session_maker = async_sessionmaker(engine, expire_on_commit=False)
