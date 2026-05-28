import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from models.validation import SendData
from cache import Redis
from models.settings import AppSettings, RedisSettings
from rabbit.settings import get_connection
from rabbit.producer import set_task


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s [ %(filename)s:%(lineno)d ] %(levelname)s %(message)s")
    app.state.settings = AppSettings()
    app.state.redis_settings = RedisSettings()
    
    app.state.redis = Redis(host=app.state.redis_settings.HOST, port=app.state.redis_settings.PORT)
    
    logging.info('Consumer подключается')
    app.state.connection = await get_connection(host=app.state.settings.HOST, port=app.state.settings.PORT,
                                                login=app.state.settings.DEFAULT_USER, password=app.state.settings.DEFAULT_PASS)
    app.state.channel = await app.state.connection.channel()
        
    await app.state.channel.declare_exchange(
        name=app.state.settings.EXCHANGE,
        type='direct'
    )
    
    logging.info(f'Создали {app.state.settings.EXCHANGE} exchange')
    
    try:
        yield
    finally:
        await app.state.connection.close()
        await app.state.redis.redis.aclose()

    
app = FastAPI(lifespan=lifespan)


@app.post('/send/')
async def go_agents_task(data: SendData):
    redis_class = app.state.redis
    ttl, limit = await redis_class.check_or_set_limit(data.user_id)
    
    if not limit:
        minutes = ttl // 60
        seconds = ttl % 60
        
        return JSONResponse(content={'error': f'Вы достигли лимита в запросах. Лимит 5 запросов в минуту. Подождите еще {minutes} минут {seconds} секунд.', 'time_response': 0, 'dev': 'ok'}, status_code=403)
        
    redis_obj = app.state.redis.redis
    task_id = await set_task(send_data=data, redis=redis_obj, channel=app.state.channel, settings=app.state.settings)
    
    return JSONResponse(content={'response': 'Ваш вопрос был принят в обработку. Ожидайте!', 'task_id': task_id}, status_code=200)
