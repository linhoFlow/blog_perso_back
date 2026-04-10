from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class CommentBase(BaseModel):
    articleId: str
    content: str
    parentId: Optional[str] = None

class CommentCreate(CommentBase):
    pass

class CommentUpdate(BaseModel):
    content: str

class CommentInDB(CommentBase):
    id: str = Field(alias="_id")
    authorId: str
    reactions: List[dict] = [] # {userId: str, type: str}
    createdAt: datetime
    updatedAt: datetime

    class Config:
        populate_by_name = True
