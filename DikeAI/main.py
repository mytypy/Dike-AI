import logging
import warnings
from contextlib import asynccontextmanager
from fastapi import FastAPI
from models.settings import RabbitMqSettings
from rabbitmq.settings import get_connection
from rabbitmq.consumer import consume_messages
from constants.constants import DIKE_AI_QUEUE


warnings.filterwarnings(
    "ignore", 
    category=UserWarning, 
    module="pydantic"
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    
    settings = RabbitMqSettings()
    logging.info('Consumer подключается')
    app.state.connection = await get_connection(host='rabbitmq', port=5672, login=settings.DEFAULT_USER, password=settings.DEFAULT_PASS)
    app.state.channel = await app.state.connection.channel()
    
    await consume_messages(channel=app.state.channel, queue_name=DIKE_AI_QUEUE)
    
    yield

    
app = FastAPI(lifespan=lifespan)