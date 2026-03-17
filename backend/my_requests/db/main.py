from fastapi.exceptions import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import insert, select, func, desc
from db.models import User, Question, History, Source
from db.utils import db_errors_to_http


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
    select q.question_id, q.name, h.created_at AS asked_at, q.question_category, q.confidence, COUNT(s.source_id) AS source_ct
    FROM 
        question q 
    INNER JOIN 
        history h ON q.question_id = h.question_id
    INNER JOIN 
        source s ON s.question_id = h.question_id 
    WHERE 
        h.user_id = :user_id
    GROUP BY 
        q.question_id,               
        q.name, 
        h.created_at, 
        q.question_category, 
        q.confidence
    ORDER BY 
        h.created_at DESC
    '''
    
    query = (
        select(
            Question.question_id,
            Question.name,
            History.created_at.label('asked_at'),
            Question.question_category,
            Question.confidence,
            func.count(Source.source_id).label('source_ct')
    )
    .join(History, Question.question_id == History.question_id)
    .join(Source, Source.question_id == History.question_id)
    .where(History.user_id == user_id)
    .group_by(
        Question.question_id,
        Question.name,
        History.created_at,
        Question.question_category,
        Question.confidence
    )
    .order_by(desc(History.created_at))
    )
    result = await session.execute(query)
        
    return result.mappings().all()


async def get_user_question_response(question_id: int, user_id: int, session: AsyncSession):
    """
    select 
 	    q.expert_response 
    FROM 
        question q 
    INNER JOIN 
        history h ON q.question_id = h.question_id
    WHERE 
        h.user_id = :user_id AND
        q.question_id = :question_id
    """
    query = (
        select(Question.expert_response,
               History.created_at.label('asked_at'),
               Question.question_category,
               Question.confidence,
               func.count(Source.source_id).label('source_ct'))
        .join(History, Question.question_id == History.question_id)
        .where(History.user_id == user_id,
               Question.question_id == question_id
               )
        .group_by(
            History.created_at,
            Question.expert_response,
            Question.question_category,
            Question.confidence
        )
        )

    response = await session.execute(query)
    
    object_or_none = response.mappings().first()
    
    if object_or_none is None:
        raise HTTPException(detail='Такого вопроса не существует или его у вас нет', status_code=404)

    return object_or_none


async def get_user_sources(question_id: int, session: AsyncSession):
    """
    select s.text, s.link
    from "source" s 
    where s.question_id = :question_id
    """
    ...
    query = select(Source.text, Source.link).where(Source.question_id == question_id)
    response = await session.execute(query)
    
    return response.mappings().all()