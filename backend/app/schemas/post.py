from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class PostCreate(BaseModel):
    observation_id: Optional[str] = None
    content: str
    image_urls: Optional[List[str]] = None


class PostResponse(BaseModel):
    id: str
    user_id: str
    observation_id: Optional[str] = None
    content: str
    image_urls: Optional[List[str]] = None
    likes_count: int = 0
    comments_count: int = 0
    created_at: datetime
    username: Optional[str] = None
    avatar_url: Optional[str] = None

    class Config:
        from_attributes = True


class CommentCreate(BaseModel):
    content: str


class CommentResponse(BaseModel):
    id: str
    post_id: str
    user_id: str
    content: str
    created_at: datetime
    username: Optional[str] = None
    avatar_url: Optional[str] = None

    class Config:
        from_attributes = True
