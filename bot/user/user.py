import asyncio
import uuid
import logging
from aiogram import Router, F
from aiogram.types import (
    Message,
    InlineQuery,
    InlineQueryResultArticle,
    InputTextMessageContent,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
    ChosenInlineResult,
    CallbackQuery
    )
from keyboard.kb import fact_check_inline_button
from requests.server import send_question
from my_redis.redis_con import redis


router = Router(name=__name__)
    

@router.inline_query()
async def inline_handler(inline_query: InlineQuery):
    logging.info(f'Пользователь еще не ввел: {inline_query.query}')
    query = inline_query.query.strip()

    if not query:
        await inline_query.answer([
            InlineQueryResultArticle(
                id="help",
                title="Введите факт для проверки",
                input_message_content=InputTextMessageContent(
                    message_text="Например: Земля плоская?"
                )
            )
        ], cache_time=1, is_personal=True)
        return
    
    elif len(query) > 4000:
        await inline_query.answer(
            results=[
                InlineQueryResultArticle(
                    id="too_long",
                    title="Слишком длинный текст",
                    input_message_content=InputTextMessageContent(
                        message_text="❌ Запрос слишком длинный"
                    )
                )
            ],
            is_personal=True
        )
        return
    else:
        request_id = str(uuid.uuid4())
        await redis.set(name=request_id, value=query, ex=20)
        
        results = [
            InlineQueryResultArticle(
                id="fact_check",
                title=f"Проверить: {query}",
                description="Нажми и затем кнопку для проверки",
                input_message_content=InputTextMessageContent(
                    message_text="⏳ Нажмите кнопку ниже для проверки..."
                ),
                reply_markup=await fact_check_inline_button(request_id=request_id)
            )
        ]
    

    await inline_query.answer(
        results,
        cache_time=1,
        is_personal=True
    )


@router.callback_query(F.data.startswith("check:"))
async def callback_handler(callback: CallbackQuery):
    logging.info(f'В дате: {callback.data}. Inline id: {callback.inline_message_id}')
    request_id = callback.data.split("check:")[-1]
    inline_message_id = callback.inline_message_id
    
    question = await redis.get(request_id)
    
    if not callback.inline_message_id:
        await callback.answer("Ошибка: нет inline_message_id", show_alert=True)
        return

    if question:
        response = await send_question(question=question, inline_id=inline_message_id, user_id=callback.from_user.id)
        
        await callback.bot.edit_message_text(
            text=response.get('response', 'Упс... Где-то ошибка. Обратитесь к @zxcmeee'),
            inline_message_id=inline_message_id
        )
    else:
        await callback.bot.edit_message_text(
            text='Вы должны были нажать на кнопку в течении 20 секунд',
            inline_message_id=inline_message_id
        )