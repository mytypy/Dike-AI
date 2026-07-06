import logging
import asyncio
import random
import warnings
import hmac
from contextlib import asynccontextmanager
from telethon import TelegramClient, events
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from my_request.request_client import request
from models.settings import RelayerSettings, DikeAISettings
from constants import CHAT_TARGETS
from news.main import set_new_in_qdrant, get_news_from_qdrant_and_rerank
from model_client.client import embed_and_rerank
from qdrant.main import qdrant
from rabbitmq.settings import rabbitmq
from rabbitmq.producer import set_new_producer


# СДЕЛАТЬ ПАРАЛЛЕЛЬНЫЙ ЗАПРОС В QDRANT И В WEB С ПОМЕТКАМИ ДЛЯ ЭКСПЕРА В DIKE AI
warnings.filterwarnings(
    "ignore", 
    category=UserWarning, 
    module="pydantic"
)

service = RelayerSettings()
api_id = service.API_ID
api_hash = service.API_HASH

client = TelegramClient("./session.session", api_id, api_hash)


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
    
    await request.init()
    await rabbitmq.init()
    await qdrant.init(retries=10)
    await embed_and_rerank.health_loop()
    
    await client.start()
    logging.info("✅ Релейер запущен и слушает события...\n")
    if qdrant.exist_later is False:
        await channel_parser()
    
    try:
        yield
    finally:
        if client.is_connected():
            await client.disconnect()
            
        await request.session.close()

    
app = FastAPI(lifespan=lifespan, docs_url=None, redoc_url=None, openapi_url=None)


@app.get('/health/')
async def healtcheck():
    return 'ok'


@app.get('/news/{user_query}/')
async def get_news(request: Request, user_query: str):
    settings = DikeAISettings()
    from_user_pasword = str(request.headers.get('PASSWORD', ''))
    
    if not hmac.compare_digest(settings.PASSWORD, from_user_pasword):
        return JSONResponse(content={'response': 'Неверный пароль'})
    
    try:
        response = await get_news_from_qdrant_and_rerank(user_query=user_query)
        
        positive_news = [i for i in response if i['score'] > 0]
    except Exception as er:
        logging.error(er)
        
        return []
    
    return positive_news
    

@client.on(events.NewMessage(chats=CHAT_TARGETS))
async def channel_listener(event):
    date = event.date
    news = event.text
    
    if news is None:
        return
    
    chat_id = event.chat_id
    entity = await client.get_entity(chat_id)
        
    if entity.username:
        link = f"https://t.me/{entity.username}"
    else:
        link = ''
    
    try:
        await set_new_producer(channel=event.chat.title, text=news, datetm=date.strftime("%Y-%m-%dT%H:%M:%SZ"), link=link)
    except Exception as er:
        logging.error(f'Неудалось поставить новость |{news[:50]}|... в очередь. Ошибка: {er}')


async def channel_parser():
    added = 0
    
    for chat_id in CHAT_TARGETS:
        channel = await client.get_entity(chat_id)
        
        if channel.username:
            link = f"https://t.me/{channel.username}"
        else:
            link = ''
            
        async for message in client.iter_messages(chat_id, limit=10):
            if not message.text:
                continue
            
            try:
                await set_new_in_qdrant(channel=channel.title, text=message.message, datetm=message.date.strftime("%Y-%m-%dT%H:%M:%SZ"), link=link)
                added += 1
            except Exception as er:
                logging.error(f'Неудалось записать новость {message.message[:50]}. Ошибка: {er}')
            else:
                await asyncio.sleep(0.5)
        
        await asyncio.sleep(random.randint(1, 3))
    
    if added == 0:
        raise RuntimeError('Ошибка при стартовом добавлении новостей')