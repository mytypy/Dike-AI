from pydantic import BaseModel, Field
from typing import List, Optional
from .agents_models import (
    SafetyOutput, ResultsOutput,
    ResponseQuestionOutput,
    NewsAnalyzeItem,
    FactForUser,
    ExpertOpinion
)


class MetaState(BaseModel):
    user_id: int = Field(description='Telegram user_id', default_factory=int)
    start_user_query: str = Field(description='Стартовый вопрос пользователя', default_factory=str)
    counter: int = Field(default=0, description='Счетчик в роутере')


class SearchState(BaseModel):
    search_data: List[dict] = Field(default_factory=list, description='Данные с поисковика')
    is_white_list: bool = Field(default=False, description='Получена ли информация из белых списков')

    
class FromNoda(BaseModel):
    prev_noda: str | None = Field(default=None, description='Предыдущая нода')


class AgentsState(BaseModel):
    safety_result: Optional[SafetyOutput] = Field(
        default_factory=lambda: SafetyOutput(reason='', is_safe=False),
        description='Результат модерации agent moderator')
    
    query: Optional[ResponseQuestionOutput] = Field(
        default_factory=lambda: ResponseQuestionOutput(response='', time_range='day', question_type='general'),
        description='Ответ Prompt engineer')
    
    validated_titles: Optional[ResultsOutput] = Field(
        default_factory=lambda: ResultsOutput(query='', results=[]),
        description='Новости, которые прошли проверку')
    
    news: List[dict] = Field(default_factory=list, description='Отпаршеные новости')
    
    from_exctractor: List[NewsAnalyzeItem] = Field(default_factory=list, description='Анализ новостей')
    
    expert_opinion: ExpertOpinion = Field(
        default_factory=lambda: ExpertOpinion(response="", facts_ids=[], verdict='ФЕЙК', confidence=0.0),
        description='Ответ эксперта'
    )
    facts_for_user: List[FactForUser] = Field(default_factory=list, description='Факты для пользователя')


class State(BaseModel):
    meta: MetaState = Field(default_factory=MetaState)
    search: SearchState = Field(default_factory=SearchState)
    noda: FromNoda = Field(default_factory=FromNoda)
    agent: AgentsState = Field(default_factory=AgentsState)