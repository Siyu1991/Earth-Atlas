from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class AchievementResponse(BaseModel):
    id: str
    name: str
    description: Optional[str] = None
    icon_url: Optional[str] = None
    category: str
    xp_reward: int = 0
    requirement_count: int = 1
    requirement_type: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class UserAchievementResponse(BaseModel):
    id: str
    user_id: str
    achievement_id: str
    progress: int = 0
    earned_at: Optional[datetime] = None
    achievement: Optional[AchievementResponse] = None

    class Config:
        from_attributes = True
