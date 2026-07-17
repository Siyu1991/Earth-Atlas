from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class MissionResponse(BaseModel):
    id: str
    title: str
    description: Optional[str] = None
    image_url: Optional[str] = None
    mission_type: str
    target_count: int = 10
    xp_reward: int = 100
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    is_active: bool = True
    created_at: datetime

    class Config:
        from_attributes = True


class UserMissionResponse(BaseModel):
    id: str
    user_id: str
    mission_id: str
    progress: int = 0
    completed: bool = False
    completed_at: Optional[datetime] = None
    mission: Optional[MissionResponse] = None

    class Config:
        from_attributes = True


class MissionProgress(BaseModel):
    progress: int
