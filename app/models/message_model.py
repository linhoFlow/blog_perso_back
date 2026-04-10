from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional

class MessageResponse(BaseModel):
    id: str
    senderId: str
    receiverId: str
    content: str
    readStatus: bool
    createdAt: datetime
