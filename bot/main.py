import asyncio
from fastapi import FastAPI
import logging
from aiogram import Dispatcher, Bot
from aiogram.types import Message, WebAppInfo, InlineKeyboardButton
from aiogram.types.input_rich_message import InputRichMessage
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.filters.command import CommandStart
from settings.settings import BotSettings, AppSettings
from settings.validation import SendData, FromTaskComplete
from main_router import router as main_router
from constants import START_MESSAGE
from my_redis.redis_con import redis
from my_request.request_client import request


class MetricsFilter(logging.Filter):
    def filter(self, record):
        return "/health/" not in record.getMessage()
    
    
bot_settings = BotSettings()
bot = Bot(token=bot_settings.TOKEN)
app = FastAPI()
    
    
@app.on_event('startup')
async def lifespan():
    logging.basicConfig(level=logging.INFO)
    access_logger = logging.getLogger("uvicorn.access")
    access_logger.addFilter(MetricsFilter())
    
    for handler in access_logger.handlers:
            handler.setFormatter(
                logging.Formatter(
                    "%(asctime)s %(levelname)s %(message)s",
                    "%Y-%m-%d %H:%M:%S"
                )
            )
            
    await redis.init(retries_for_ping=10)
    await request.init()

    asyncio.create_task(dp.start_polling(bot))
    
    try:
        yield
    finally:
        await redis.close()
        await request.session.close()
        await bot.close()


@app.on_event("shutdown")
async def shutdown_event():
    await bot.session.close()


@app.get('/health/')
async def healtcheck():
    return 'ok'
    

dp = Dispatcher()
dp.include_router(main_router)


@dp.message(CommandStart())
async def start(message: Message):
    settings = AppSettings()
    
    builder = InlineKeyboardBuilder()
    builder.add(InlineKeyboardButton(
        text="Открыть Mini App",
        web_app=WebAppInfo(url=f"{settings.WEBAPP_URL}/")
    ))
    
    await bot.send_rich_message(chat_id=message.chat.id, rich_message=InputRichMessage(markdown=START_MESSAGE)) # markdown формат, так как текст в этом формате, иначе был бы html


@app.post('/send_action/')
async def send_message_to_user(data: SendData):
    await bot.edit_message_text(
        inline_message_id=data.inline_id,
        text=data.message
    )


@app.post('/send_data_from_complete_task/')
async def send_msg_from_task_complete(data: FromTaskComplete):
    expert: str = data.expert
            
    await bot.edit_message_text(
        inline_message_id=data.inline_id,
        text=f'{expert}\n\nДумал над ответом: {round(data.time_response, 2)} секунд'
        )