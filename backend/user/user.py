from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from utils.utils import is_auth
from db.config import get_db_session
from my_requests.db.main import get_user_history, get_user_question_response, get_user_sources


router = APIRouter(prefix='/user', tags=['Работа с пользователем'])


@router.get('/questions/')
async def get_questions(session: AsyncSession = Depends(get_db_session), auth = Depends(is_auth)):
    user_id: int = int(auth.get('sub'))
    history = await get_user_history(user_id=user_id, session=session)
            
    return {'response': history}


@router.get('/questions/{question_id}')
async def get_question(question_id: int, session: AsyncSession = Depends(get_db_session), auth = Depends(is_auth)):
    user_id: int = int(auth.get('sub'))
    
    question = await get_user_question_response(question_id=question_id, user_id=user_id, session=session)
    sources = await get_user_sources(question_id=question_id, session=session)
    
    return {**question, "sources": sources}


# Добавить отправку запросов и сделать чек в реальном времени