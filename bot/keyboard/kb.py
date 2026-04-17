from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ReplyKeyboardMarkup,
    KeyboardButton
    )

async def fact_keyboard():
    keyboard = [[KeyboardButton(text='Проверить факт/новость')]]
    
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


async def main_menu_keyboard():
    keyboard = [[KeyboardButton(text='Назад в меню')]]
    
    return ReplyKeyboardMarkup(keyboard=keyboard, resize_keyboard=True)


async def fact_check_inline_button(request_id):
    return InlineKeyboardMarkup(
                inline_keyboard=[
                    [
                        InlineKeyboardButton(
                            text="🔍 Проверить",
                            callback_data=f"check:{request_id}"
                        )
                    ]
                ]
            )