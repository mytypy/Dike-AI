from pydantic import BaseModel, Field
from typing import List, Optional
from .agents_models import (
    SafetyOutput, ResultsOutput,
    ResponseQuestionOutput,
    NewsAnalyzeItem,
    FactForUser,
    ExpertOpinion,
    SearchData,
    TelegramData
)    


class State(BaseModel):
    #---META STATE---
    user_id: int = Field(description='Telegram user_id', default_factory=int)
    redis_task: str = Field(description='ID задачи дл смены статуса в redis', default_factory=str)
    start_user_query: str = Field(description='Стартовый вопрос пользователя', default_factory=str)
    counter: int = Field(default=0, description='Счетчик в роутере')
    #----------------
    
    #---SEARCH STATE---
    search_data: List[SearchData] = Field(default_factory=list, description='Данные с поисковика')
    is_white_list: bool = Field(default=False, description='Получена ли информация из белых списков')
    telegram_data: List[TelegramData] = Field(default_factory=list, description='Ответ от телеграм клиента')
    #------------------
    
    #---NODA---
    prev_noda: str | None = Field(default=None, description='Предыдущая нода')
    #----------
    
    #---AGENT STATE---
    safety_result: Optional[SafetyOutput] = Field(
        default_factory=lambda: SafetyOutput(reason='', is_safe=False),
        description='Результат модерации agent moderator')
    
    query: Optional[ResponseQuestionOutput] = Field(
        default_factory=lambda: ResponseQuestionOutput(response='', time_range='day', question_type='general'),
        description='Ответ Prompt engineer')
    
    validated_titles: Optional[ResultsOutput] = Field(
        default_factory=lambda: ResultsOutput(query='', results=[]),
        description='Новости, которые прошли проверку')
    
    news: List[SearchData] = Field(default_factory=list, description='Отпаршеные новости')
    
    from_exctractor: List[NewsAnalyzeItem] = Field(default_factory=list, description='Анализ новостей')
    
    expert_opinion: ExpertOpinion = Field(
        default_factory=lambda: ExpertOpinion(response="", facts_ids=[], verdict='ФЕЙК', confidence=0.0),
        description='Ответ эксперта'
    )
    facts_for_user: List[FactForUser] = Field(default_factory=list, description='Факты для пользователя')