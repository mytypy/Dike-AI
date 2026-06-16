import asyncio

from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, Depends
from utils.utils import is_auth, re_type
from db.config import get_db_session
from my_requests.db.main import get_questions_count, get_user_history, get_user_question_response, get_user_sources, get_user_stats
from models.validators import Query
from my_requests.server.main import send_question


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