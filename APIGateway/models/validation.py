from pydantic import BaseModel, Field


class SendData(BaseModel):
    inline_id: str
    user_id: int
    question: str
    from_out: str | None = Field(default='web')