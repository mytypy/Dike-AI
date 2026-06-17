import logging
import warnings
from contextlib import asynccontextmanager
from fastapi import FastAPI
from models.settings import RabbitMqSettings
from rabbitmq.settings import get_connection
from rabbitmq.consumer import consume_messages
from functions.redis.redis_con import redis
from functions.dike_requests.api_client import request


warnings.filterwarnings(
    "ignore", 
    category=UserWarning, 
    module="pydantic"
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [ %(filename)s:%(lineno)d ] %(levelname)s %(message)s")
    await request.init()
    
    settings = RabbitMqSettings()
    
    logging.info('Подключение к Redis...')
    for i in range(1, 11):
        try:
            await redis.redis.ping()
            break
        
        except Exception as er:
            logging.error(f'Неудалось подключиться к Redis: {er}')
    else:
        raise RuntimeError('Неудалось подключиться к Redis')
        
    logging.info('Подключение к RabbitMQ...')
    
    for i in range(1, 10):
        logging.info(f'Пробуем подключиться и создать канал RabbitMQ №{i}')
        try:
            app.state.connection = await get_connection(host=settings.HOST, port=settings.PORT, login=settings.DEFAULT_USER, password=settings.DEFAULT_PASS)
            app.state.channel = await app.state.connection.channel()
            
            break
        except Exception as er:
            logging.error(f'Ошибка при подключении или создании канала. Ошибка: {er}')
    else:
        raise RuntimeError('Неудалось подключиться к RabbitMQ')
    
    await consume_messages(channel=app.state.channel, queue_name=settings.QUEUE,
                           exchange_name=settings.EXCHANGE, routing_key=settings.ROUTING_KEY)
    
    yield

    
app = FastAPI(lifespan=lifespan)