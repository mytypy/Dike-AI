import logging
import json
from aio_pika.abc import AbstractRobustChannel, AbstractIncomingMessage
from rabbitmq.settings import rabbitmq
from news.main import set_new_in_qdrant


async def on_message(message: AbstractIncomingMessage):
    decode_msg = message.body
    json_msg = json.loads(decode_msg)
    news = json_msg['text']
    
    try:
        await set_new_in_qdrant(channel=json_msg['channel'], text=news, datetm=json_msg['datetm'], link=json_msg['link'])
    except Exception as er:
        logging.error(f'Неудалось записать новость |{news[:50]}|... Ошибка: {er}')
        
        await message.nack(requeue=False)
    else:
        await message.ack()
        logging.info(f'Успешно записали новость |{news[:50]}| в Qdrant')


async def consume_messages(queue_name: str, exchange_name: str) -> None:    
    consumer_channel: AbstractRobustChannel = rabbitmq.channel
    await consumer_channel.set_qos(prefetch_count=10)
    
    logging.info(f'Consumer начинает свою работу с очередью {queue_name} и exchange {exchange_name}')
    
    await rabbitmq.main_queue.consume(on_message)