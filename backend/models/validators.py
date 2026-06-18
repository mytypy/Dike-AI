from pydantic import BaseModel, Field


class InitData(BaseModel):
    initData: str


class Query(BaseModel):
    query: str = Field(..., min_length=10, max_length=1000)


class FromDikeAI(BaseModel):
    user_id: int
    facts: list[dict] | str | list
    expert: str
    user_question: str
    verdict: str
    confidence: float