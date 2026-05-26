from typing import Optional
from datetime import datetime
from pydantic import BaseModel

class MessageBase(BaseModel):
    title: str
    content: Optional[str] = None
    type: str = "notice"

class MessageCreate(MessageBase):
    user_id: int
    related_id: Optional[int] = None

class MessageUpdate(BaseModel):
    is_read: Optional[bool] = None

class MessageResponse(MessageBase):
    id: int
    user_id: int
    is_read: bool
    related_id: Optional[int] = None
    created_at: datetime

    class Config:
        from_attributes = True
