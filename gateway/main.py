import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from models.validation import SendData
from cache import Redis
from models.settings import AppSettings
from rabbit.settings import get_connection, MQ_QUEUE, MQ_ROUTING_KEY, MQ_EXCHANGE
from constants import REDIS_HOST
from rabbit.producer import set_task


@asynccontextmanager
async def lifespan(app: FastAPI):
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    app.state.redis = Redis(host=REDIS_HOST)
    settings = AppSettings()
    
    logging.info('Consumer подключается')
    app.state.connection = await get_connection(host='rabbitmq', port=5672, login=settings.DEFAULT_USER, password=settings.DEFAULT_PASS)
    app.state.channel = await app.state.connection.channel()
    queue = await app.state.channel.declare_queue(name=MQ_QUEUE, durable=True)
    
    exchange = await app.state.channel.declare_exchange(
        name=MQ_EXCHANGE,
        type='direct'
    )
    
    await queue.bind(exchange, routing_key=MQ_ROUTING_KEY)
    logging.info(f'Забиндили очередь {MQ_QUEUE}')
    
    try:
        yield
    finally:
        await app.state.connection.close()
        await app.state.redis.redis.aclose()

    
app = FastAPI(lifespan=lifespan)


@app.post('/send/')
async def go_agents_task(data: SendData):
    # redis = app.state.redis
    # ttl, limit = await redis.check_or_set_limit(data.user_id)
    
    # if not limit:
    #     minutes = ttl // 60
    #     seconds = ttl % 60
        
    #     return JSONResponse(content={'error': f'Вы достигли лимита в запросах. Лимит 5 запросов в минуту. Подождите еще {minutes} минут {seconds} секунд.', 'time_response': 0, 'dev': 'ok'}, status_code=403)
    redis = app.state.redis.redis
    
    task_id = await set_task(user_id=data.user_id, question=data.question, redis=redis, channel=app.state.channel)
    
    return JSONResponse(content={'response': 'Ваш вопрос был принят в обработку. Ожидайте!', 'task_id': task_id}, status_code=200)
