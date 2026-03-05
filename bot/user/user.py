import textwrap
import asyncio
from typing import List
from aiogram import Router, F
from aiogram.types import Message
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from keyboard.kb import main_menu_keyboard, fact_keyboard
from requests.server import send_question


router = Router(name=__name__)


async def split_for_telegram(text: str, limit: int = 4096) -> List:
    return textwrap.wrap(
        text,
        width=limit,
        break_long_words=True,
        replace_whitespace=False
    )
    
    
class QuestionState(StatesGroup):
    question = State()
    

async def check_or_set_wait(message: Message, state: FSMContext):
    """Проверяет, есть ли текущее состояние. Если состояние есть, то пользователь уведомляется об это, а иначе мы ставим состояние"""
    current_state = await state.get_state()
        
    if current_state == QuestionState.question.state:
        await message.answer(
            text='Подождите, я выполняю ваш прежний запрос...⌛'
        )
        return 'Sended'
        
    await state.set_state(QuestionState.question)
    
    
@router.message(F.text == 'Проверить факт/новость')
async def fact_checker(message: Message, state: FSMContext):
    type_wat = await check_or_set_wait(message=message, state=state)
    
    if type_wat == 'Sended':
        return
    
    await message.answer(
        text='Отправь мне новость или факт для проверки.',
        reply_markup=await main_menu_keyboard()
    )


@router.message(F.text == 'Назад в меню')
async def go_back(message: Message, state: FSMContext):
    data = await state.get_state()
    
    if data is None:
        return
    
    await state.clear()
    await message.answer(
        text='Мы в меню',
        reply_markup=await fact_keyboard()
    )


@router.message(QuestionState.question)
async def get_question(message: Message, state: FSMContext):
    await state.update_data(question=message.text)
    
    data = await state.get_data()
    await state.clear()
    
    await summary(message, state, data)


async def summary(message: Message, state: FSMContext, data: dict):
    question = data['question']
    
    result = await send_question(question=question, user_id=message.from_user.id)
    error = result.get('error')
    
    if error:
        await message.answer(
            text=error,
            reply_markup=await fact_keyboard()
        )
        print(result['dev'])
        await message.answer(text=f'Думал над ответом: {result['time_response']} секунд')
        return
    else:
        indexing_facts: list[str] = result['facts']
        expert: str = result['expert']
        fact_ids: list[int] = result['fact_ids']
        
        await message.answer(
            text='--------- Источники данных ---------'
        )
        for fact_id in fact_ids:
            chunked = await split_for_telegram(text=indexing_facts[fact_id - 1])
            
            for chunk in chunked:
                await message.answer(text=chunk)
                await asyncio.sleep(0.2)
            else:
                await message.answer(text='-'*40)
            
        await message.answer(
            text=f'''
Вердикт эксперта:

{expert}
''', reply_markup=await fact_keyboard()
        )
        await message.answer(text=f'Думал над ответом: {result['time_response']} секунд')