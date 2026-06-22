import json
import logging
import uuid
import redis.asyncio as aioredis
from aio_pika import Message
from aio_pika.abc import AbstractRobustChannel
from models.validation import SendData
from models.settings import AppSettings


async def set_task(send_data: SendData, redis: aioredis.Redis, channel: AbstractRobustChannel):
    settings = AppSettings()
    
    task_id = str(uuid.uuid4())
    user_id = send_data.user_id
    
    data = {
        **send_data.model_dump(),
        'task_id': task_id
    }
    
    message = Message(
        body=json.dumps(data, ensure_ascii=False).encode(),
        content_type="application/json",
        delivery_mode=2
    )
    exchange = await channel.get_exchange(settings.EXCHANGE)
    
    await exchange.publish(
        message,
        routing_key=settings.ROUTING_KEY
    )
    logging.info(f'Поставили задачу {task_id}: {send_data.question[:50]}... для пользователя {user_id} в очередь')
    await redis.set(f"task:{task_id}_{user_id}", "processing")
    
    return task_id