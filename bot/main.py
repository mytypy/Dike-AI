import asyncio
import textwrap
from typing import List
from fastapi import FastAPI
import logging
from aiogram import Dispatcher, Bot
from aiogram.types import Message
from aiogram.filters.command import CommandStart
from settings.settings import BotSettings
from settings.validation import SendData, FromTaskComplete, FromTaskError
from keyboard.kb import fact_keyboard
from main_router import router as main_router


bot_settings = BotSettings()
bot = Bot(token=bot_settings.TOKEN)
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
'''
    )


@app.post('/send_action/')
async def send_message_to_user(data: SendData):
    await bot.send_message(
        chat_id=data.user_id,
        text=data.message
    )


@app.post('/send_data_from_complete_task/')
async def send_msg_from_task_complete(data: FromTaskComplete):
    expert: str = data.expert
        
    await bot.send_message(
        chat_id=data.user_id,
        text='--------- Вердикт эксперта ---------'
    )
            
    await bot.send_message(
        chat_id=data.user_id,
        text=f'{expert}',
        reply_markup=await fact_keyboard()
        )

    await bot.send_message(chat_id=data.user_id, text=f'Думал над ответом: {round(data.time_response, 2)} секунд')


@app.post('/send_data_from_error_task/')
async def send_msg_from_task_complete(data: FromTaskError):
    await bot.send_message(
        chat_id=data.user_id,
        text=data.error
    )
    logging.error(data.dev)
    await bot.send_message(chat_id=data.user_id, text=f'Думал над ответом: {round(data.time_response, 2)} секунд')
