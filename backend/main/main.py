import sys
from pathlib import Path


BASE_DIR = Path(__file__).resolve().parent.parent
sys.path.append(str(BASE_DIR))


import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, APIRouter
from fastapi.middleware.cors import CORSMiddleware
import redis.asyncio as aioredis
from auth.auth import router as auth_router
from modules.user.user import router as user_router
from fastapi import Depends
from utils.utils import is_auth
from db.models import QuestionType
from models.settings import AppSettings
from my_requests.server.api_client import request
from db.config import cfg, engine
from my_redis.redis import redis
from rabbitmq.settings import rabbitmq
from rabbitmq.consumer import consume_messages
from models.settings import RabbitMqSettings


class MetricsFilter(logging.Filter):
    def filter(self, record):
        return "/health/" not in record.getMessage()
    
    
@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = RabbitMqSettings()
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [ %(filename)s:%(lineno)d ] %(levelname)s %(message)s")
    access_logger = logging.getLogger("uvicorn.access")
    access_logger.addFilter(MetricsFilter())
    
    for handler in access_logger.handlers:
        handler.setFormatter(
            logging.Formatter(
                "%(asctime)s %(levelname)s %(message)s",
                "%Y-%m-%d %H:%M:%S"
            )
        )
    
    await redis.init()
    
    await cfg.wait_db(engine=engine, retries=15)
    await request.init()
    
    await rabbitmq.init(retries_for_connect=10, retries_for_channels=5)
    await consume_messages(channel=await rabbitmq.get_channel, queue_name=settings.SET_USER_QUEUE,
                           exchange_name=settings.SET_USER_EXCHANGE, routing_key=settings.SET_USER_ROUTING_KEY)
    
    try:
        yield
    finally:
        await redis.get_redis.close()
        await rabbitmq.close()
        await engine.dispose()
        await request.session.close()
    
    
app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)
api = APIRouter(prefix='/api')
settings = AppSettings()

origins = [
    settings.DOMAIN
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get('/health/')
async def healtcheck():
    return 'ok'


@api.get('/categories/')
async def get_categories(_ = Depends(is_auth)):
    cat = [i.value.capitalize() for i in QuestionType]
    
    return cat


@api.get('/status/{task_id}/')
async def check_task(task_id: str, auth = Depends(is_auth)):
    redi: aioredis.Redis = await redis.get_redis
    status = await redi.get(f'task:{task_id}_{auth.get('sub')}')
    
    if status not in ('processing', None):
        await redi.delete(f'task:{task_id}_{auth.get('sub')}')
    
    return {'status': status}


api.include_router(auth_router)
api.include_router(user_router)
app.include_router(api)