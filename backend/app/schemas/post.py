from datetime import datetime
from typing import List, Optional

from pydantic import BaseModel, Field


class PostImageInput(BaseModel):
    storage_url: str
    thumbnail_url: Optional[str] = None
    width: Optional[int] = None
    height: Optional[int] = None


class PostCreate(BaseModel):
    observation_id: Optional[str] = None
    content: str = Field(min_length=1, max_length=3000)
    images: List[PostImageInput] = Field(default_factory=list, max_length=9)
    image_urls: Optional[List[str]] = None
    location_name: Optional[str] = Field(default=None, max_length=200)
    topic_ids: List[str] = Field(default_factory=list, max_length=10)
    species_ids: List[str] = Field(default_factory=list, max_length=10)
    visibility: str = "public"


class CommentCreate(BaseModel):
    content: str = Field(min_length=1, max_length=1000)
    parent_id: Optional[str] = None


class ToggleState(BaseModel):
    active: bool = True


class ShareCreate(BaseModel):
    channel: str = Field(default="system", max_length=30)


class ModerateState(BaseModel):
    status: str = Field(pattern="^(approved|published|pending|flagged|hidden|removed)$")


class PostResponse(BaseModel):
    id: str
    user_id: str
    content: str
    image_urls: Optional[List[str]] = None
    location_name: Optional[str] = None
    visibility: str = "public"
    status: str = "published"
    likes_count: int = 0
    comments_count: int = 0
    favorites_count: int = 0
    shares_count: int = 0
    created_at: datetime

    model_config = {"from_attributes": True}


class CommentResponse(BaseModel):
    id: str
    post_id: str
    user_id: str
    parent_id: Optional[str] = None
    content: str
    likes_count: int = 0
    status: str = "published"
    created_at: datetime

    model_config = {"from_attributes": True}
