import logging
import json
from aio_pika.abc import AbstractRobustChannel, AbstractIncomingMessage
from db.config import SessionMaker
from my_requests.db.main import set_user, get_category_id, set_question, set_history, set_sources
from utils.utils import get_enum_name
from my_redis.redis import redis as rediss


async def on_message(message: AbstractIncomingMessage):
    un_decoded_data: bytes = message.body
    data: dict = json.loads(un_decoded_data)
    user_taks_id_in_redis = data['task_id']
    redis = rediss.redis
    user_id = data['user_id']
    
    logging.info(f'Принял задачу на вставку от пользователя {user_id}')
    
    try:
        async with SessionMaker() as session:
            async with session.begin(): # Если будет ROLLBACK, то выбросится исключение
                user_id = data['user_id']
                    
                await set_user(user_id=user_id, session=session)
                category = await get_enum_name(name=data['verdict'])
                    
                category_id = await get_category_id(category_name=category, session=session)
                question_id = await set_question(user_question=data['user_question'], expert=data['expert'],
                                                    category_type_id=category_id, confidence=data['confidence'],
                                                    session=session)
                    
                await set_history(user_id=user_id, question_id=question_id, session=session)
                    
                data_to_insert = [{'question_id': question_id, 'text': fact['text'], 'link': fact['link'], 'source_level': fact['source_number']} for fact in data['facts']]
                if data_to_insert:
                    await set_sources(data_to_insert=data_to_insert, session=session)
                    
    except Exception as er:
        logging.error(f'Возникла ошибка при вставке истории пользователя {user_id}. Ошибка: {er}')
        await message.nack(requeue=True)
    
    logging.info(f'Вставка для пользователя {user_id} прошла успешно')
    await redis.set(user_taks_id_in_redis, question_id, ex=45)
    
    await message.ack()    
    
    
async def consume_messages(channel: AbstractRobustChannel, queue_name: str, exchange_name: str, routing_key: str) -> None:    
    await channel.set_qos(prefetch_count=30)
    
    queue = await channel.declare_queue(name=queue_name, durable=True)
    exchange = await channel.declare_exchange(name=exchange_name)
    
    await queue.bind(exchange, routing_key=routing_key)
    
    logging.info(f'Consumer начинает свою работу с очередью {queue_name} и exchange {exchange_name}')
    
    await queue.consume(on_message)