import logging
import warnings
from contextlib import asynccontextmanager
from fastapi import FastAPI
from models.settings import RabbitMqSettings
from rabbitmq.settings import get_connection
from rabbitmq.consumer import consume_messages


warnings.filterwarnings(
    "ignore", 
    category=UserWarning, 
    module="pydantic"
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [ %(filename)s:%(lineno)d ] %(levelname)s %(message)s")
    
    settings = RabbitMqSettings()
    logging.info('Consumer подключается')
    app.state.connection = await get_connection(host=settings.HOST, port=settings.PORT, login=settings.DEFAULT_USER, password=settings.DEFAULT_PASS)
    app.state.channel = await app.state.connection.channel()
    
    await consume_messages(channel=app.state.channel, queue_name=settings.QUEUE,
                           exchange_name=settings.EXCHANGE, routing_key=settings.ROUTING_KEY)
    
    yield

    
app = FastAPI(lifespan=lifespan)