from fastapi import APIRouter, Depends
from fastapi.responses import JSONResponse
from sqlalchemy.ext.asyncio import AsyncSession

from .auth_conf import UserAuth
from backend.db.config import get_db_session
from backend.my_requests.db.main import set_user, get_user
from backend.models.validators import InitData


router = APIRouter(prefix='/auth', tags=['Работа с авторизацией'])


@router.post('/login')
async def login_user(data: InitData, session: AsyncSession = Depends(get_db_session)):
    auth = UserAuth()
    
    try:
        user_id = 1124518724
    except Exception:
        return JSONResponse(content={'response': 'Вы передали не InitData!'})
    
    user = await get_user(user_id=user_id, session=session)
    
    expire_minutes = auth.jwt_secret.ACCESS_TOKEN_EXPIRE_MINUTES
    access_token = await auth.create_acess_token(user_id=user_id, expire_minutes=expire_minutes)
              
    return JSONResponse(content={'accessToken': access_token})


@router.post('/register')
async def register_user(data: InitData, session: AsyncSession = Depends(get_db_session)):
    auth = UserAuth()
    
    try:
        user_id = 1124518724
    except Exception:
        return JSONResponse(content={'response': 'Вы передали не InitData!'})
    
    await set_user(user_id, session=session)
     
    expire_minutes = auth.jwt_secret.ACCESS_TOKEN_EXPIRE_MINUTES
    access_token = await auth.create_acess_token(user_id=user_id, expire_minutes=expire_minutes)
    
    return JSONResponse(content={'accessToken': access_token})