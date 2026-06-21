import logging
import warnings
from contextlib import asynccontextmanager
from fastapi import FastAPI
from models.settings import RabbitMqSettings
from rabbitmq.consumer import consume_messages
from rabbitmq.settings import rabbitmq
from functions.redis.redis_con import redis
from functions.dike_requests.api_client import request


warnings.filterwarnings(
    "ignore", 
    category=UserWarning, 
    module="pydantic"
)


@asynccontextmanager
async def lifespan():
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [ %(filename)s:%(lineno)d ] %(levelname)s %(message)s")
    await request.init()
    
    settings = RabbitMqSettings()
    
    await redis.init(retries_for_ping=10)
    await rabbitmq.init(retries_for_connect=10, retries_for_channels=5)
    
    await consume_messages(queue_name=settings.QUEUE, exchange_name=settings.EXCHANGE, routing_key=settings.ROUTING_KEY)
    
    try:
        yield
    finally:
        await redis.close()
        await rabbitmq.close()

    
app = FastAPI(lifespan=lifespan)