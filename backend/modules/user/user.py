import asyncio
import hmac
import logging

from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, Depends, Request, HTTPException
from utils.utils import is_auth, re_type, get_enum_name
from db.config import get_db_session
from my_requests.db.main import (
        get_questions_count, get_user_history,
        get_user_question_response,
        get_user_sources,
        get_user_stats, set_user,
        get_category_id,
        set_question,
        set_history,
        set_sources
        )

from models.validators import Query, FromDikeAI
from models.settings import AppSettings
from my_requests.server.main import send_question
from starlette import status


router = APIRouter(prefix='/user', tags=['Работа с пользователем'])


@router.get('/questions/')
async def get_questions(session: AsyncSession = Depends(get_db_session), auth = Depends(is_auth)):
    user_id: int = int(auth.get('sub'))
    history = await get_user_history(user_id=user_id, session=session)
            
    return history


@router.get('/questions/{question_id}/')
async def get_question(question_id: int, session: AsyncSession = Depends(get_db_session), auth = Depends(is_auth)):
    user_id: int = int(auth.get('sub'))
    
    question = await get_user_question_response(question_id=question_id, user_id=user_id, session=session)
    sources = await get_user_sources(question_id=question_id, session=session)
    
    return {**question, "sources": sources}


@router.post('/questions/query/')
async def make_query(data: Query, auth = Depends(is_auth)):
    user_id: int = int(auth.get('sub'))
    
    response = await send_question(question=data.query, user_id=user_id)
    
    return response


@router.get('/statistic/')
async def get_stats(auth = Depends(is_auth), session: AsyncSession = Depends(get_db_session)):
    user_id: int = int(auth.get('sub'))
    stats_response = await get_user_stats(user_id=user_id, session=session)
    count = await get_questions_count(user_id=user_id, session=session)
    
    stats = await asyncio.to_thread(re_type, stats_response)
    
    return {'question_count': count[0], 'stats': stats}


@router.post('/set_user_new/')
async def set_user_new_in_db(data: FromDikeAI, request: Request, session: AsyncSession = Depends(get_db_session)):
    settings = AppSettings()    
    from_dike_header = request.headers.get('secret-header', '')
    
    if not hmac.compare_digest(from_dike_header, settings.SECRET_HEADER):
        raise HTTPException(detail='Неверный header', status_code=status.HTTP_403_FORBIDDEN)

    async with session.begin(): # Если будет ROLLBACK, то выбросится исключение
        user_id = data.user_id
        
        await set_user(user_id=user_id, session=session)
        category = await get_enum_name(name=data.verdict)
        
        category_id = await get_category_id(category_name=category, session=session)
        question_id = await set_question(user_question=data.user_question, expert=data.expert,
                                         category_type_id=category_id, confidence=data.confidence,
                                         session=session)
        
        await set_history(user_id=user_id, question_id=question_id, session=session)
        
        logging.info(f'Вставляем: {data.facts}')
        data_to_insert = [{'channel': fact.get('channel'), 'question_id': question_id, 'text': fact['text'], 'link': fact['link'], 'source_level': fact['source_number']} for fact in data.facts]
        if data_to_insert:
            await set_sources(data_to_insert=data_to_insert, session=session)
    
    return {'question_id': question_id}