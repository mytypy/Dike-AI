from typing import List
from pydantic import BaseModel, Field


class SendData(BaseModel):
    user_id: int
    question: str