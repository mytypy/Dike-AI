from pydantic import BaseModel, Field
from typing import List


class Choicer(BaseModel):
    title: str = Field(..., description='Заголовок новости')
    relevant: bool = Field(..., description='Подходит ли нам эта новость')
    score: float = Field(..., ge=0.0, le=1.0, description='Оценка сходства')
    
    
class ResultsOutput(BaseModel):
    query: str = Field(..., description='Новость, которую запросил пользователь')
    results: List[Choicer]
    

class ResponseQuestionOutput(BaseModel):
    response: str = Field(..., description='Сформулированный ответ')
    
    
class State:
    query: str
    titles: List[dict] = []
    validated_titles: List[Choicer] = []
    selected_titles: List[Choicer] = []