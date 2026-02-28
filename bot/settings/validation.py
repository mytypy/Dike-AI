from pydantic import BaseModel


class SendData(BaseModel):
    user_id: int
    message: str