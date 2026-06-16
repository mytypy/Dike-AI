import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))

from logging.config import fileConfig  # noqa: E402
import asyncio # noqa: E402

from sqlalchemy.ext.asyncio import async_engine_from_config # noqa: E402
from sqlalchemy.ext.asyncio import AsyncEngine # noqa: E402

from alembic import context # noqa: E402
from db import models # noqa: E402 
from db.config import Config # noqa: E402


# Alembic Config
cfg = Config()
config = context.config
url = cfg.direct_url.replace('%', '%%')
config.set_main_option("sqlalchemy.url", url)

# Подключение логгера
if config.config_file_name is not None:
    fileConfig(config.config_file_name)

# Метадата для автогенерации
target_metadata = models.Model.metadata


def run_migrations_offline() -> None:
    """Run migrations in 'offline' mode."""
    url = config.get_main_option("sqlalchemy.url")
    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
    )

    with context.begin_transaction():
        context.run_migrations()


def do_run_migrations(connection):
    context.configure(connection=connection, target_metadata=target_metadata)
    with context.begin_transaction():
        context.run_migrations()


async def run_migrations_online() -> None:
    """Run migrations in 'online' mode with async engine."""
    connectable: AsyncEngine = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=None,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()


if context.is_offline_mode():
    run_migrations_offline()
else:
    asyncio.run(run_migrations_online())