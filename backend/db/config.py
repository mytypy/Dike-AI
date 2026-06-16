import sys
import logging
import asyncio
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from typing import AsyncGenerator # noqa: E402
from sqlalchemy import text # noqa: E402
from sqlalchemy.pool import NullPool # noqa: E402 
from sqlalchemy.ext.asyncio import create_async_engine, AsyncEngine, async_sessionmaker # noqa: E402
from sqlalchemy.exc import OperationalError # noqa: E402
from models.settings import DatabaseSettings # noqa: E402


class Config:
    
    def __init__(self):
        self.settings = DatabaseSettings()
    
    @property
    def async_url(self) -> str:
        env: DatabaseSettings = self.settings
        
        return f'postgresql+asyncpg://{env.USER}:{env.PASSWORD}@{env.PG_BOUNCER_HOST}:{env.PG_BOUNCER_PORT}/{env.DB}'

    @property
    def direct_url(self) -> str:
        env = self.settings
        
        return f'postgresql+asyncpg://{env.USER}:{env.PASSWORD}@{env.HOST}:{env.PORT}/{env.DB}'

    async def wait_db(self, engine: AsyncEngine, retries=30) -> None: # Проверка на то, готова ли БД принимать запросы
        logging.info(engine.url)
        for i in range(retries):
            try:
                async with engine.connect() as conn:
                    await conn.execute(text("SELECT 1"))
                    
                logging.info(f"{self.settings.PG_BOUNCER_HOST} работает и готов принимать SQL запросы")
                
                return
            except OperationalError:
                logging.info(f"{self.settings.PG_BOUNCER_HOST} не готова ({i+1}/{retries})")
                
                await asyncio.sleep(2)

        raise RuntimeError(f"{self.settings.PG_BOUNCER_HOST} недоступна")


cfg = Config()
engine = create_async_engine(cfg.async_url,
    poolclass=NullPool,
    connect_args={
        "statement_cache_size": 0
    })
SessionMaker = async_sessionmaker(engine, expire_on_commit=False)


async def get_db_session() -> AsyncGenerator:
    async with SessionMaker() as session:
        yield session