from fastapi.exceptions import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import insert
from backend.db.models import User
from backend.db.utils import db_errors_to_http
        

@db_errors_to_http    
async def set_user(user_id: int, session: AsyncSession) -> User:
    await session.execute(insert(User).values(user_id=user_id))
    await session.commit()
    
    result = await session.get(User, user_id)
    
    return result


@db_errors_to_http
async def get_user(user_id: int, session: AsyncSession) -> User:
    user = await session.get(User, user_id)
    
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    
    return user