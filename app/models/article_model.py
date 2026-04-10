from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime

class ArticleBase(BaseModel):
    title: str
    content: str
    isPublic: bool = True
    allowComments: bool = True
    coverImage: Optional[str] = None

class ArticleCreate(ArticleBase):
    pass

class ArticleUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    isPublic: Optional[bool] = None
    allowComments: Optional[bool] = None
    coverImage: Optional[str] = None

class ArticleInDB(ArticleBase):
    id: str = Field(alias="_id")
    authorId: str
    commentCount: int = 0
    likes: List[str] = []
    createdAt: datetime
    updatedAt: datetime

    class Config:
        populate_by_name = True
