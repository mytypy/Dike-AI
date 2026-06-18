from fastapi.exceptions import HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import insert, select, func, desc
from db.models import User, Question, History, Source, NewsTypes
from db.utils import db_errors_to_http
from sqlalchemy.dialects.postgresql import insert as upsert
from typing import Literal


@db_errors_to_http
async def set_user(user_id: int, session: AsyncSession) -> User:
    stmt = (
        upsert(User)
        .values(user_id=user_id)
        .on_conflict_do_nothing(index_elements=["user_id"]) # Если конфликт с этим полем, то мы ничего не делаем
        .returning(User.user_id) # Возваращаем user_id пользователя(1, 2, и т.п)
    )

    await session.execute(stmt)    
    

@db_errors_to_http
async def get_user(user_id: int, session: AsyncSession) -> User:
    user = await session.get(User, user_id)
    
    return user


@db_errors_to_http
async def get_user_history(user_id: int, session: AsyncSession):
    '''
    select q.expert_response, q.question_id, q.name, h.created_at AS asked_at, nt."name" , q.confidence, COUNT(s.source_id) AS source_ct
    FROM 
        question q 
    INNER JOIN 
    	news_type nt on q.question_category_id = nt.question_category_id 
    INNER JOIN
        history h ON q.question_id = h.question_id
    LEFT JOIN 
        source s ON s.question_id = h.question_id 
    WHERE 
        h.user_id = :user_id
    GROUP BY 
        q.question_id,               
        q.name, 
        h.created_at, 
        q.question_category_id, 
        q.confidence,
        nt."name" 
    ORDER BY 
        h.created_at DESC
    '''
    
    query = (
        select(
            Question.question_id,
            Question.name,
            History.created_at.label('asked_at'),
            NewsTypes.name.label('question_category'),
            Question.confidence,
            func.count(Source.source_id).label('source_ct')
    )
    .join(NewsTypes, Question.question_category_id == NewsTypes.question_category_id)
    .join(History, Question.question_id == History.question_id)
    .outerjoin(Source, Source.question_id == History.question_id)
    .where(History.user_id == user_id)
    .group_by(
        Question.question_id,
        Question.name,
        History.created_at,
        NewsTypes.name,
        Question.confidence
    )
    .order_by(desc(History.created_at))
    )
    result = await session.execute(query)
        
    return result.mappings().all()


@db_errors_to_http
async def get_user_question_response(question_id: int, user_id: int, session: AsyncSession):
    """
    select 
 	    q.expert_response, q.name, h.created_at as asked_at, q.confidence, nt.name as question_category, COUNT(s.source_id) as source_ct
    FROM 
        question q 
    INNER JOIN 
    	news_type nt on q.question_category_id = nt.question_category_id 
    inner JOIN
        history h ON q.question_id = h.question_id
    LEFT JOIN
        source s ON s.question_id = h.question_id 
    WHERE 
        h.user_id = :user_id AND
        q.question_id = :question_id
    GROUP BY 
        q.expert_response
        q.name,
        h.created_at,
        q.confidence,
        nt.name
    """
    query = (
        select(
               Question.question_id,
               Question.expert_response,
               Question.name,
               History.created_at.label('asked_at'),
               Question.confidence,
               NewsTypes.name.label('question_category'),
               func.count(Source.source_id).label('source_ct'))
        .join(NewsTypes, Question.question_category_id == NewsTypes.question_category_id)
        .join(History, Question.question_id == History.question_id)
        .outerjoin(Source, Source.question_id == History.question_id)
        .where(History.user_id == user_id,
               Question.question_id == question_id
               )
        .group_by(
            Question.question_id,
            Question.expert_response,
            Question.name,
            History.created_at,
            Question.confidence,
            NewsTypes.name
        )
        )

    response = await session.execute(query)
    
    object_or_none = response.mappings().first()
    
    if object_or_none is None:
        raise HTTPException(detail='Такого вопроса не существует или его у вас нет', status_code=404)

    return object_or_none


@db_errors_to_http
async def get_user_sources(question_id: int, session: AsyncSession):
    """
    select s.text, s.link, s.source_level
    from "source" s 
    where s.question_id = :question_id
    """
    query = select(Source.text, Source.link, Source.source_level).where(Source.question_id == question_id).order_by(desc(Source.source_level))
    response = await session.execute(query)
    
    return response.mappings().all()


@db_errors_to_http
async def get_user_stats(user_id: int, session: AsyncSession):
    '''
    select nt."name", COUNT(q.question_id) FILTER (WHERE h.user_id = :user_id) AS question_count
    from news_type nt
        left join question q on nt.question_category_id = q.question_category_id 
        left join history h on h.question_id = q.question_id 
	
    group by nt.name
    order by question_count DESC
    '''
    question_count = (
        func.count(Question.question_id)
        .filter(History.user_id == user_id)
        .label('question_count')
    )
    query = (
        select(NewsTypes.name,
               question_count
               )
        .outerjoin(Question, NewsTypes.question_category_id == Question.question_category_id)
        .outerjoin(History, History.question_id == Question.question_id)
        .group_by(NewsTypes.name)
        .order_by(question_count.desc())
    )
    
    response = await session.execute(query)
    
    return response.all()


@db_errors_to_http
async def get_questions_count(user_id: int, session: AsyncSession):
    '''
    select COUNT(q.question_id )
    from history h
        inner join question q using (question_id)

    where h.user_id = :user_id
    '''
    query = (
        select(func.count(Question.question_id).label('question_count'))
        .join(History, History.question_id == Question.question_id)
        .where(History.user_id == user_id)
    )
    
    response = await session.execute(query)
    
    return response.one()


@db_errors_to_http
async def get_category_id(category_name: Literal['ПРАВДА', 'ФЕЙК', 'ЗАБЛУЖДЕНИЕ', 'ЧАСТИЧНАЯ ПРАВДА', 'НЕТ ДАННЫХ', 'ОШИБКА'], session: AsyncSession):
    query = select(NewsTypes.question_category_id).where(NewsTypes.name == category_name)
    result = await session.execute(query)
    
    return result.scalar()


@db_errors_to_http
async def set_question(user_question: str, expert: str, category_type_id: int, confidence: float, session: AsyncSession):
    query = insert(Question).values(name=user_question, expert_response=expert, question_category_id=category_type_id, confidence=confidence).returning(Question.question_id)
    result = await session.execute(query)
        
    return result.scalar()


@db_errors_to_http
async def set_history(user_id: int, question_id: int, session: AsyncSession):
    query = insert(History).values(user_id=user_id, question_id=question_id)
    
    await session.execute(query)


@db_errors_to_http
async def set_sources(data_to_insert: list[dict], session: AsyncSession):
    query = insert(Source).values(data_to_insert)
    
    await session.execute(query)