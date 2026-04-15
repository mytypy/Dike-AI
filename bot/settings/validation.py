from pydantic import BaseModel


class SendData(BaseModel):
    user_id: int
    message: str


class FromTaskComplete(BaseModel):
    expert: str
    time_response: float | int
    user_id: int


class FromTaskError(BaseModel):
    error: str
    dev: str
    time_response: float | int
    user_id: int