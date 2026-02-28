import asyncio
from fastapi import FastAPI
import logging
from aiogram import Dispatcher, Bot
from aiogram.types import Message
from aiogram.filters.command import CommandStart
from settings.settings import BotSettings
from settings.validation import SendData
from keyboard.kb import fact_keyboard
from main_router import router as main_router


bot_settings = BotSettings()
bot = Bot(token=bot_settings.TOKEN)
app = FastAPI()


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
        text='Привет, я, Dike AI. Я умный агент',
        reply_markup=await fact_keyboard()
    )


@app.post('/send_message/')
async def send_message_to_user(data: SendData):
    await bot.send_message(
        chat_id=data.user_id,
        text=data.message
    )