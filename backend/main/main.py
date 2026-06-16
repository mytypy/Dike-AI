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


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [ %(filename)s:%(lineno)d ] %(levelname)s %(message)s")
    access_logger = logging.getLogger("uvicorn.access")
    
    for handler in access_logger.handlers:
        handler.setFormatter(
            logging.Formatter(
                "%(asctime)s %(levelname)s %(message)s",
                "%Y-%m-%d %H:%M:%S"
            )
        )
        
    app.state.redis = aioredis.Redis(host='redis', decode_responses=True)
    await cfg.wait_db(engine=engine, retries=15)
    await request.init()
    
    try:
        yield
    finally:
        await app.state.redis.aclose()
    
    
app = FastAPI(lifespan=lifespan)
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


@api.get('/categories/')
async def get_categories(_ = Depends(is_auth)):
    cat = [i.value.capitalize() for i in QuestionType]
    
    return cat


@api.get('/status/{task_id}/')
async def check_task(task_id: str, auth = Depends(is_auth)):
    redis: aioredis.Redis = await app.state.redis
    status = await redis.get(f'task:{task_id}_{auth.get('sub')}')
    
    if status not in ('processing', None):
        await redis.delete(f'task:{task_id}_{auth.get('sub')}')
    
    return {'status': status}


api.include_router(auth_router)
api.include_router(user_router)
app.include_router(api)