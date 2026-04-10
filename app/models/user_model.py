from pydantic import BaseModel, EmailStr, Field
from typing import Optional
from datetime import datetime

class UserBase(BaseModel):
    fullName: str
    email: EmailStr
    username: str

class UserCreate(UserBase):
    password: str

class UserUpdate(BaseModel):
    fullName: Optional[str] = None
    email: Optional[EmailStr] = None
    bio: Optional[str] = None
    avatar: Optional[str] = None
    notificationSettings: Optional[dict] = None
    isPublic: Optional[bool] = None

class UserInDB(UserBase):
    id: str = Field(alias="_id")
    password: str
    bio: Optional[str] = ""
    avatar: Optional[str] = ""
    notificationSettings: dict = Field(default_factory=lambda: {
        "email": True,
        "push": False,
        "newArticle": True,
        "newFriend": True
    })
    isPublic: bool = True
    resetCode: Optional[str] = None
    createdAt: datetime
    updatedAt: datetime

    class Config:
        populate_by_name = True
