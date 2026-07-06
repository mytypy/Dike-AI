import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from models.validation import SendData
from rabbit.settings import rabbitmq
from rabbit.producer import set_task
from cache import redis


class MetricsFilter(logging.Filter):
    def filter(self, record):
        return "/health/" not in record.getMessage()
    
    
@asynccontextmanager
async def lifespan(app: FastAPI):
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
            
            
    await rabbitmq.init(retries_for_connect=10, retries_for_channels=5, retries_for_exchange=5)
    await redis.init(retries_for_ping=10)
    
    try:
        yield
    finally:
        await rabbitmq.close()
        await redis.close()
        
    
app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)


@app.post('/send/')
async def go_agents_task(data: SendData):
    redis_class = redis
    ttl, limit = await redis_class.check_or_set_limit(data.user_id)
    
    # if not limit:
    #     minutes = ttl // 60
    #     seconds = ttl % 60
        
    #     return JSONResponse(content={'error': f'Вы достигли лимита в запросах. Лимит 5 запросов в минуту. Подождите еще {minutes} минут {seconds} секунд.', 'time_response': 0, 'dev': 'ok'}, status_code=403)
        
    redis_obj = await redis.get_redis
    task_id = await set_task(send_data=data, redis=redis_obj, channel=await rabbitmq.get_channel())
    
    return JSONResponse(content={'response': 'Ваш вопрос был принят в обработку. Ожидайте!', 'task_id': task_id}, status_code=200)


@app.get('/health/')
async def healtcheck():
    return 'ok'