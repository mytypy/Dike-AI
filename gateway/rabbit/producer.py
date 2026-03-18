import json
import logging
import uuid
from aio_pika import Message
from aio_pika.abc import AbstractRobustChannel
from rabbit.settings import MQ_EXCHANGE, MQ_ROUTING_KEY
import redis.asyncio as aioredis


async def set_task(user_id: int, question: str, redis: aioredis.Redis, channel: AbstractRobustChannel):
    task_id = str(uuid.uuid4())
    
    data = {
        'user_id': user_id,
        'question': question,
        'task_id': task_id
    }
    
    message = Message(
        body=json.dumps(data, ensure_ascii=False).encode(),
        content_type="application/json",
        delivery_mode=2
    )
    exchange = await channel.get_exchange(MQ_EXCHANGE)
    
    await exchange.publish(
        message,
        routing_key=MQ_ROUTING_KEY
    )
    logging.info(f'Поставили задачу {task_id}: {question[:50]}... для пользователя {user_id} в очередь')
    await redis.set(f"task:{task_id}_{user_id}", "processing")
    
    return task_id