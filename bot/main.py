import asyncio
import textwrap
from typing import List
from fastapi import FastAPI
import logging
from aiogram import Dispatcher, Bot
from aiogram.types import Message, WebAppInfo, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.filters.command import CommandStart
from aiogram.client.session.aiohttp import AiohttpSession
from settings.settings import BotSettings, AppSettings
from settings.validation import SendData, FromTaskComplete
from main_router import router as main_router


bot_settings = BotSettings()
session = AiohttpSession(proxy="socks5://v2raya:20170")
bot = Bot(token=bot_settings.TOKEN, session=session)
app = FastAPI()


async def split_for_telegram(text: str, limit: int = 4096) -> List:
    return textwrap.wrap(
        text,
        width=limit,
        break_long_words=True,
        replace_whitespace=False
    )
    
    
@app.on_event('startup')
async def lifespan():
    logging.basicConfig(level=logging.INFO)
    asyncio.create_task(dp.start_polling(bot))


@app.on_event("shutdown")
async def shutdown_event():
    await bot.session.close()
    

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
    
    
    await message.answer(
        text='''
Привет! Я Dike AI — мультиагентная система верификации медиаконтента 🌐
Помогаю бороться с фейками и кликбейтом.

### Как это работает:

1. Быстрая проверка из чата
Ты можешь обратиться ко мне из любого чата с помощью команды:
@dikeAIbot <новость/факт>

После этого ты получишь вердикт эксперта без источников.
Чтобы посмотреть источники, нужно перейти в WEB-версию.

2. Полный функционал в WEB-версии
Ты можешь зайти в WEB-версию и опробовать все возможности приложения.
''', reply_markup=builder.as_markup()
    )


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