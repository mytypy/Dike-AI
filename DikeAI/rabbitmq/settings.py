import aio_pika
from aio_pika.abc import AbstractRobustConnection


async def get_connection(**kwargs) -> AbstractRobustConnection:
    return await aio_pika.connect_robust(**kwargs)