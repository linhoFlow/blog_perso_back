from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class NotificationBase(BaseModel):
    userId: str
    type: str  # 'like', 'comment', 'friend_request', 'friend_accepted'
    content: str
    relatedId: Optional[str] = None # e.g. articleId or requestId
    isRead: bool = False

class NotificationCreate(NotificationBase):
    pass

class NotificationInDB(NotificationBase):
    id: str = Field(alias="_id")
    createdAt: datetime

    class Config:
        populate_by_name = True
