from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from utils.utils import is_auth
from db.config import get_db_session
from my_requests.db.main import get_user_history


router = APIRouter(prefix='/user', tags=['Работа с пользователем'])


@router.get('/questions/')
async def get_questions(session: AsyncSession = Depends(get_db_session), auth = Depends(is_auth)):
    user_id: dict = auth.get('sub')
    history = await get_user_history(user_id=int(user_id), session=session)
            
    return {'response': history}


@router.get('/questions/{question_id}')
async def get_question(question_id: int):
    ...