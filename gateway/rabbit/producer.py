import json
import logging
from aio_pika import Message
from aio_pika.abc import AbstractRobustConnection, AbstractRobustChannel
from rabbit.settings import MQ_EXCHANGE, MQ_ROUTING_KEY


async def set_task(user_id: int, question: str, connection: AbstractRobustConnection, channel: AbstractRobustChannel):
    data = {
        'user_id': user_id,
        'question': question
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
    logging.info(f'Поставили задачу: {question[:50]}... для пользователя {user_id} в очередь')