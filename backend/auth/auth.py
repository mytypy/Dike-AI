from fastapi import APIRouter, Depends, Request
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from .auth_conf import UserAuth
from db.config import get_db_session
from my_requests.db.main import set_user, get_user
from models.validators import InitData
from utils.utils import is_refresh_token, is_auth


router = APIRouter(prefix='/auth', tags=['Работа с авторизацией'])


@router.post('/handshake/')
async def handshake(_ = Depends(is_auth)):    
    return JSONResponse({'response': 'Ok'})


@router.post('/authorization/')
async def auth_user(request: Request, data: InitData, session: AsyncSession = Depends(get_db_session), auth: UserAuth = Depends(UserAuth)):    
    try:
        # user_id = await auth.telegram_validate(init_data=data.model_dump())
        user_id = 112248141
    except Exception:
        return JSONResponse(content={'response': 'Вы передали не InitData!'})
    
    user = await get_user(user_id=user_id, session=session)
    
    if not user:
        await set_user(user_id, session=session)
        await session.commit()
    
    response = await auth.get_tokens(request=request, user_id=user_id)
    
    return response


@router.post('/refresh/')
async def refresh_tokens(request: Request, refresh = Depends(is_refresh_token), auth: UserAuth = Depends(UserAuth)):
    user_id = int(refresh.get('sub'))
    
    response = await auth.get_tokens(request=request, user_id=user_id)
    
    return response 