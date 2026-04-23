from pydantic import BaseModel, Field
from typing import List, Optional, Literal


class SafetyOutput(BaseModel):
    reason: str = Field(description="Причина блокировки для пользователя. Пусто, если is_safe=true.")
    is_safe: bool = Field(description="Безопасен ли запрос и относится ли он к фактчекингу?")


class Choicer(BaseModel):
    id: int = Field(description='ID сниппета из входного списка')
    relevant: bool = Field(description='Подходит ли нам эта новость')
    score: float = Field(ge=0.0, le=1.0, description='Оценка сходства')

    
class ResultsOutput(BaseModel):
    query: str = Field(description='Новость, которую запросил пользователь')
    results: List[Choicer]    


class ResponseQuestionOutput(BaseModel):
    response: str = Field(description='Сформулированный ответ')
    time_range: Literal["day", "week", "month", "year", "none"] = Field(
        description="Свежесть запроса. Срочные новости/слухи -> 'day' или 'week'. Исторические или научные факты -> 'none'."
    )
    
    question_type: Literal["news", "general"] = Field(
        description="Категория поиска. Если это текущие события, политика, происшествия, слухи -> 'news'. Если это наука, медицина, история, биография -> 'general'."
    )
    

class Claim(BaseModel):
    statement: str = Field(description="Четкое утверждение, сформулированное в одном предложении. Например: 'Инфляция выросла на 5%'.")
    quote: str = Field(description="Точная цитата из текста, подтверждающая это утверждение.")
    claim_type: Literal["STATISTIC", "QUOTE", "FACT", "OPINION", "PREDICTION"] = Field(default="FACT", description="Тип утверждения.")
    confidence: int = Field(description="Насколько уверенно автор заявляет это (0-100).", default=80, ge=0, le=100)


class ContentAnalysis(BaseModel):
    summary: str = Field(description="Единое связное краткое содержание всей статьи.")
    key_claims: List[Claim] = Field(description="Список ключевых тезисов, фактов и заявлений, требующих внимания.")
    tone: Literal["NEUTRAL", "BIASED", "CLICKBAIT", "SCIENTIFIC", "SATIRICAL", "PROMOTIONAL"] = Field(description="Общий тон статьи.")


class FinalSummary(BaseModel):
    summary: str = Field(description="Единое связное краткое содержание всей статьи.")
    tone: Literal["NEUTRAL", "BIASED", "CLICKBAIT", "SCIENTIFIC", "SATIRICAL", "PROMOTIONAL"] = Field(description="Общий тон статьи.")


class ExpertOpinion(BaseModel):
    response: str = Field(description="Развернутое аналитическое заключение (эссе). Текст должен быть связным, содержать прямой ответ и аргументацию.")
    facts_ids: List[int] = Field(description="Список уникальных ID фактов (из входных данных), которые были использованы для формирования этого ответа.")
    verdict: Literal["ПРАВДА", "ФЕЙК", "ЗАБЛУЖДЕНИЕ", "ЧАСТИЧНАЯ ПРАВДА", "НЕТ ДАННЫХ"] = Field(description="Итоговый статус новости/факта")
    confidence: float = Field(ge=0.0, le=100.0, description='Оцени в числах (от 0 до 100), насколько полно и надежно предоставленные факты доказывают твой вердикт')
    

class State(BaseModel):
    start_query: str = Field(description='Стартовый вопрос пользователя')
    user_id: int = Field(description='Telegram user_id')
    safety_result: Optional[SafetyOutput] = Field(default_factory=None, description='Результат модерации')
    counter: int = Field(default=0, description='Счетчик в роутерах')
    query: Optional[ResponseQuestionOutput] = Field(default_factory=None, description='Ответ Prompt engineer')
    search_data: List[dict] = Field(default_factory=list, description='Данные с поисковика')
    is_info_from_white_list: bool = Field(default=False, description='Получена ли информация из белых списков')
    validated_titles: Optional[ResultsOutput] = Field(default_factory=None, description='Новости, которые прошли проверку')
    news: List[dict] = Field(default_factory=list, description='Отпаршеные новости')
    from_parse_news: List[dict] = Field(default_factory=list, description='Отпаршеные новости')
    from_exctractor: List[ContentAnalysis] = Field(default_factory=list, description='Анализ постов')
    facts_for_user: List[dict[str, str, str]] = Field(default_factory=list, description='Факты для пользователя')
    expert_opinion: ExpertOpinion = Field(
    default_factory=lambda: ExpertOpinion(response="", facts_ids=[], verdict='ФЕЙК', confidence=0.0),
    description='Ответ эксперта'
)