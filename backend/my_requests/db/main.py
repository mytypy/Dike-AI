import asyncio

from fastapi.exceptions import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import insert, select, func, desc
from backend.db.models import User, Question, History, Source
from backend.db.utils import db_errors_to_http


async def set_user(user_id: int, session: AsyncSession) -> User:
    await session.execute(insert(User).values(user_id=user_id))
    await session.commit()
    
    result = await session.get(User, user_id)
    
    return result


async def get_user(user_id: int, session: AsyncSession) -> User:
    user = await session.get(User, user_id)
    
    if not user:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    
    return user


async def get_user_history(user_id: int, session: AsyncSession):
    '''
    select q.id, q.name, h.created_at, q.question_category, q.confidence, COUNT(s.id) AS source_ct
    FROM 
        question q 
    INNER JOIN 
        history h ON q.id = h.question_id
    INNER JOIN 
        source s ON s.question_id = h.question_id 
    WHERE 
        h.user_id = 1124518724
    GROUP BY 
        q.id,               
        q.name, 
        h.created_at, 
        q.question_category, 
        q.confidence
    ORDER BY 
        h.created_at DESC
    '''
    
    query = (
        select(
            Question.id,
            Question.name,
            History.created_at.label('asked_at'),
            Question.question_category,
            Question.confidence,
            func.count(Source.id).label('source_ct')
    )
    .join(History, Question.id == History.question_id)
    .join(Source, Source.question_id == History.question_id)
    .where(History.user_id == user_id)
    .group_by(
        Question.id,
        Question.name,
        History.created_at,
        Question.question_category,
        Question.confidence
    )
    .order_by(desc(History.created_at))
    )
    result = await session.execute(query)
        
    return result.mappings().all()


async def get_question(question_id: int):
    query = select(Question.expert_response).where(Question.id == question_id)