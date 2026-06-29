from pydantic import BaseModel


class EmbeddingsRequest(BaseModel):
    query: str


class RerankRequest(BaseModel):
    query: str
    condidates: list[str]