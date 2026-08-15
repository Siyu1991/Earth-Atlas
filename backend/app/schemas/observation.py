from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class ObservationCreate(BaseModel):
    species_id: Optional[str] = None
    image_url: Optional[str] = None
    latitude: float
    longitude: float
    address: Optional[str] = None
    notes: Optional[str] = None
    confidence_score: Optional[float] = None
    ai_identified: bool = False
    identified_species_name: Optional[str] = None
    weather: Optional[str] = None
    temperature: Optional[float] = None
    altitude_m: Optional[float] = None
    horizontal_accuracy_m: Optional[float] = None
    location_source: Optional[str] = None
    location_captured_at: Optional[datetime] = None


class ObservationUpdate(BaseModel):
    species_id: Optional[str] = None
    notes: Optional[str] = None
    address: Optional[str] = None


class ObservationResponse(BaseModel):
    id: str
    user_id: str
    species_id: Optional[str] = None
    image_url: Optional[str] = None
    latitude: float
    longitude: float
    address: Optional[str] = None
    notes: Optional[str] = None
    confidence_score: Optional[float] = None
    ai_identified: bool = False
    identified_species_name: Optional[str] = None
    weather: Optional[str] = None
    temperature: Optional[float] = None
    likes_count: int = 0
    comments_count: int = 0
    created_at: datetime
    username: Optional[str] = None
    species_name: Optional[str] = None

    class Config:
        from_attributes = True
