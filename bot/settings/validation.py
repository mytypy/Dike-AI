from pydantic import BaseModel


class SendData(BaseModel):
    inline_id: int
    message: str


class FromTaskComplete(BaseModel):
    expert: str
    time_response: float | int
    inline_id: str