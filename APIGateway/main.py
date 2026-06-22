import logging
import asyncio
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.responses import JSONResponse
from models.validation import SendData
from cache import Redis
from models.settings import AppSettings, RedisSettings
from rabbit.settings import get_connection
from rabbit.producer import set_task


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
            
            
    app.state.settings = AppSettings()
    app.state.redis_settings = RedisSettings()
    exchange_name = app.state.settings.EXCHANGE
    
    for i in range(1, 11):
        logging.info(f'Пробуем подключиться к Redis. Попытка №{i}')
        try:
            app.state.redis = Redis(host=app.state.redis_settings.HOST, port=app.state.redis_settings.PORT)
            await app.state.redis.redis.ping() # Пинг к серверу
            break
        
        except Exception as er:
            logging.error(f'Неудалось подключиться к Redis. Ошибка: {er}')
            await asyncio.sleep(1)
    else:
        raise RuntimeError("Redis недоступен")
    
    logging.info('Redis успешно работает')
            
    logging.info('Consumer подключается')
    for i in range(1, 10):
        logging.info(f'Попытка №{i}. Пробуем подключиться к RabbitMQ')
        try:
            app.state.connection = await get_connection(host=app.state.settings.HOST, port=app.state.settings.PORT,
                                                            login=app.state.settings.DEFAULT_USER, password=app.state.settings.DEFAULT_PASS)
            break
        except Exception as er:
            logging.error(f'Неудалось подключиться. Пробуем еще раз. Ошибка: {er}')
            await asyncio.sleep(3)
    else:
        raise RuntimeError("RabbitMQ недоступен")
    
    logging.info('Успешно подключились к RabbitMQ')
    
    for i in range(1, 15):
        logging.info(f'Попытка №{i}. Пробуем получить exchange: |< {exchange_name} >| созданный DikeAI')
        try:
            app.state.channel = await app.state.connection.channel()
            await app.state.channel.get_exchange(name=exchange_name)
            
            break
        except Exception as er:
            logging.error(f'Неудалось получить exchange, созданный DikeAI. Пробуем еще раз. Ошибка: {er}')
            await asyncio.sleep(3)
    else:
        raise RuntimeError("Exchange недоступен")
    
    logging.info(f'Получили {exchange_name} exchange')
    
    try:
        yield
    finally:
        if hasattr(app.state, "connection"): # Проверяем, создались ли переменные
            await app.state.connection.close()

        if hasattr(app.state, "redis"):
            await app.state.redis.aclose()

    
app = FastAPI(lifespan=lifespan)


@app.post('/send/')
async def go_agents_task(data: SendData):
    redis_class = app.state.redis
    ttl, limit = await redis_class.check_or_set_limit(data.user_id)
    
    # if not limit:
    #     minutes = ttl // 60
    #     seconds = ttl % 60
        
    #     return JSONResponse(content={'error': f'Вы достигли лимита в запросах. Лимит 5 запросов в минуту. Подождите еще {minutes} минут {seconds} секунд.', 'time_response': 0, 'dev': 'ok'}, status_code=403)
        
    redis_obj = app.state.redis.redis
    task_id = await set_task(send_data=data, redis=redis_obj, channel=app.state.channel, settings=app.state.settings)
    
    return JSONResponse(content={'response': 'Ваш вопрос был принят в обработку. Ожидайте!', 'task_id': task_id}, status_code=200)


@app.get('/health/')
async def healtcheck():
    return 'ok'