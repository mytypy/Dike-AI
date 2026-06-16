from pydantic import BaseModel, Field


class InitData(BaseModel):
    initData: str


class Query(BaseModel):
    query: str = Field(..., min_length=10, max_length=1000)