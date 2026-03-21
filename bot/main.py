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
from aiogram.fsm.context import FSMContext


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
Привет! Я Dike AI — мультиагентная система верификации медиаконтента. 🌐
Я помогаю бороться с фейками и кликбейтом.

Как это работает:
1️⃣ Отправьте мне сомнительный факт или новость.
2️⃣ Я соберу данные из источников по всему миру.
3️⃣ Вы получите четкий ответ: правда это, ложь или манипуляция (с цитатами и ссылками).

Жмите "Проверить факт/новость", чтобы узнать правду! ⚡️
''',
        reply_markup=await fact_keyboard()
    )


@app.post('/send_action/')
async def send_message_to_user(data: SendData):
    await bot.send_message(
        chat_id=data.user_id,
        text=data.message
    )


@app.post('/send_data_from_complete_task/')
async def send_msg_from_task_complete(data: FromTaskComplete):    
    indexing_facts: list[str] = data.facts
    expert: str = data.expert
    verdict = expert.verdict
    fact_ids: list[int] = data.fact_ids
        
    await bot.send_message(
        chat_id=data.user_id,
        text='--------- Источники данных ---------'
    )
    for fact_id in fact_ids:
        chunked = await split_for_telegram(text=indexing_facts[fact_id - 1])
        
        for chunk in chunked:
            await bot.send_message(chat_id=data.user_id, text=chunk)
            await asyncio.sleep(0.3)
        else:
            await bot.send_message(chat_id=data.user_id, text='-'*40)
            
    await bot.send_message(
        chat_id=data.user_id,
        text=f'''
Вердикт эксперта:

{expert}

Вывод: {verdict}
''', reply_markup=await fact_keyboard()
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