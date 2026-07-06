import json
import logging
from aio_pika import Message
from rabbitmq.settings import rabbitmq


async def set_new_producer(channel: str, text: str, datetm: str, link: str):
    data = {
        'channel': channel,
        'text': text,
        'datetm': datetm,
        'link': link
    }
    
    message = Message(
            body=json.dumps(data, ensure_ascii=False).encode(),
            content_type="application/json",
            delivery_mode=2
        )
            
    await rabbitmq.exchange.publish(
        message,
        routing_key=rabbitmq.settings.SET_NEWS_ROUTING_KEY
    )
    
    logging.info('Поставили задачу на вставку овости в очередь')