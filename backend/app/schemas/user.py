from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class UserCreate(BaseModel):
    email: str
    username: str
    password: str
    display_name: Optional[str] = None


class UserLogin(BaseModel):
    email: str
    password: str


class UserUpdate(BaseModel):
    display_name: Optional[str] = None
    bio: Optional[str] = None
    avatar_url: Optional[str] = None
    cover_url: Optional[str] = None
    location_name: Optional[str] = None
    membership_title: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: "UserResponse"


class TokenRefresh(BaseModel):
    refresh_token: str


class UserResponse(BaseModel):
    id: str
    email: str
    username: str
    display_name: Optional[str] = None
    avatar_url: Optional[str] = None
    cover_url: Optional[str] = None
    location_name: Optional[str] = None
    membership_title: Optional[str] = None
    is_verified_observer: bool = False
    bio: Optional[str] = None
    level: int = 1
    xp: int = 0
    total_observations: int = 0
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    is_active: bool = True
    is_admin: bool = False
    created_at: datetime

    class Config:
        from_attributes = True


class UserPublic(BaseModel):
    id: str
    username: str
    display_name: Optional[str] = None
    avatar_url: Optional[str] = None
    bio: Optional[str] = None
    level: int = 1
    xp: int = 0
    total_observations: int = 0
    created_at: datetime

    class Config:
        from_attributes = True


class WechatLogin(BaseModel):
    code: str


class GoogleLogin(BaseModel):
    token: str


class AppleLogin(BaseModel):
    token: str


TokenResponse.model_rebuild()
