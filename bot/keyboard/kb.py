from aiogram.types import (
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    )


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