from pydantic import BaseModel, Field
from typing import List, Union, Optional


class Choicer(BaseModel):
    id: int = Field(..., description='ID сниппета из входного списка')
    relevant: bool = Field(..., description='Подходит ли нам эта новость')
    score: float = Field(..., ge=0.0, le=1.0, description='Оценка сходства')
    
    
class ResultsOutput(BaseModel):
    query: str = Field(..., description='Новость, которую запросил пользователь')
    results: List[Choicer]
    

class ResponseQuestionOutput(BaseModel):
    response: str = Field(..., description='Сформулированный ответ')
    
    
class State(BaseModel):
    start_query: str
    query: Optional[ResponseQuestionOutput] = None
    search_data: List[dict] = Field(default_factory=list)
    validated_titles: Optional[ResultsOutput] = None
    selected_titles: List[Choicer] = Field(default_factory=list)
