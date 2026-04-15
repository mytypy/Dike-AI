from pydantic import BaseModel, Field


class SendData(BaseModel):
    user_id: int
    question: str
    from_out: str | None = Field(default='web')