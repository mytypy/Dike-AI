from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


async def fact_keyboard():
    keyboard = [[KeyboardButton(text='Проверить факт/новость')]]
    
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


async def main_menu_keyboard():
    keyboard = [[KeyboardButton(text='Назад в меню')]]
    
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)