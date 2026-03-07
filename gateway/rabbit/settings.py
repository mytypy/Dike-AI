import aio_pika
from aio_pika.abc import AbstractRobustConnection


MQ_QUEUE = "DikeAI_tasks"
MQ_ROUTING_KEY = 'task'
MQ_EXCHANGE = 'tasks'


async def get_connection(**kwargs) -> AbstractRobustConnection:
    return await aio_pika.connect_robust(**kwargs)