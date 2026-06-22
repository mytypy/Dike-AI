import logging
import json
from aio_pika import Message
from aio_pika.abc import AbstractRobustChannel
from models.settings import RabbitMqSettings
from rabbitmq.settings import rabbitmq


async def set_user_producer(user_id: int, facts: list[dict] | str, expert: str, user_question: str, verdict: str, confidence: float, task_id: str):
    settings = RabbitMqSettings()
    producer_channel: AbstractRobustChannel = await rabbitmq.get_producer_channel
    
    data = {
        'user_id': user_id, 
        'facts': facts,
        'expert': expert,
        'user_question': user_question,
        'verdict': verdict,
        'confidence': confidence,
        'task_id': task_id
        }
    
    message = Message(
            body=json.dumps(data, ensure_ascii=False).encode(),
            content_type="application/json",
            delivery_mode=2
        )
    
    exchange = await producer_channel.get_exchange(settings.SET_USER_EXCHANGE)
        
    await exchange.publish(
        message,
        routing_key=settings.SET_USER_ROUTING_KEY
    )
    
    logging.info(f'Поставили задачу: {task_id} на вставку в очередь для пользователя {user_id}')