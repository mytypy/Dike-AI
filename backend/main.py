from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import redis.asyncio as aioredis
from auth.auth import router as auth_router
from modules.user.user import router as user_router
from fastapi import Depends
from utils.utils import is_auth
from db.models import QuestionType


@asynccontextmanager
async def lifespan(app: FastAPI):
    app.state.redis = aioredis.Redis(host='redis', decode_responses=True)
    
    try:
        yield
    finally:
        await app.state.redis.aclose()
    
    
app = FastAPI(
    lifespan=lifespan,
    title="Dike AI API",
    description="Описание API Dike AI",
    version="1.0.0",
    swagger_ui_parameters={"lang": "ru"}
)

origins = [
    "http://localhost:4173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get('/categories/')
async def get_categories(_ = Depends(is_auth)):
    cat = [i.value.capitalize() for i in QuestionType]
    
    return cat


@app.get('/status/{task_id}/')
async def check_task(task_id: str, auth = Depends(is_auth)):
    redis: aioredis.Redis = await app.state.redis
    status = await redis.get(f'task:{task_id}_{auth.get('sub')}')
    
    if status not in ('processing', None):
        await redis.delete(f'task:{task_id}_{auth.get('sub')}')
    
    return {'status': status}


app.include_router(auth_router)
app.include_router(user_router)