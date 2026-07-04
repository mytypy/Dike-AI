from datetime import datetime
from pydantic import BaseModel, Field, BeforeValidator
from typing import List, Literal, Annotated


class SafetyOutput(BaseModel):
    reason: str = Field(description="Причина блокировки для пользователя. Пусто, если is_safe=true.")
    is_safe: bool = Field(description="Безопасен ли запрос и относится ли он к фактчекингу?")


class TelegramData(BaseModel):
    score: float = Field(description='Оценка релевантности от реранкера')
    news: str = Field(description='Текст новости')
    channel: str = Field(description='Канал, откуда мы взяли новость')
    link: str = Field(description='Ссылка на телеграм канал')
    date: Annotated[datetime, BeforeValidator(lambda x: datetime.fromisoformat(x.replace("Z", "+00:00")))] = Field(description='Дата выпуска новости')
    

class SearchData(BaseModel):
    snippet: str = Field(description='Мини текст статьи')
    link: str = Field(description='Ссылка на сайт, откуда была взята новость')
    title: str = Field(description='Заголовок новости')
    text: str = Field(default=None, description='Полный текст статьи/новости')
    
    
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
    

class Facts(BaseModel):
    declared_sources: List[str] = Field(description='Источники, на которые ссылается автор')
    manipulation_markers: List[str] = Field(description='Красные флаги в тексте. Попытки манипуляции')
    verifiable_facts: List[str] = Field(description='Сухие проверенные утдверждения')


class ContentAnalysis(BaseModel):
    summary: str = Field(description="Единое связное краткое содержание всей статьи.")
    facts: Facts
    tone: Literal["NEUTRAL", "BIASED", "CLICKBAIT", "SCIENTIFIC", "SATIRICAL", "PROMOTIONAL"] = Field(description="Общий тон статьи.")


class NewsAnalyzeItem(BaseModel):
    news: SearchData
    analyze: ContentAnalysis


class FactForUser(BaseModel):
    text: str
    link: str
    channel: str | None = Field(default=None)
    source_number: int


class ExpertOpinion(BaseModel):
    response: str = Field(description="Развернутое аналитическое заключение (эссе). Текст должен быть связным, содержать прямой ответ и аргументацию.")
    facts_ids: List[int] = Field(description="Список уникальных ID фактов (из входных данных), которые были использованы для формирования этого ответа.")
    verdict: Literal["ПРАВДА", "ФЕЙК", "ЗАБЛУЖДЕНИЕ", "ЧАСТИЧНАЯ ПРАВДА", "НЕТ ДАННЫХ"] = Field(description="Итоговый статус новости/факта")
    confidence: float = Field(ge=0.0, le=100.0, description='Оцени в числах (от 0 до 100), насколько полно и надежно предоставленные факты доказывают твой вердикт')