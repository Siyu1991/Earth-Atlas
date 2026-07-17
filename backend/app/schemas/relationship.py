from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class RelationshipCreate(BaseModel):
    species_a_id: str
    species_b_id: str
    relationship_type: str
    description: Optional[str] = None
    evidence_url: Optional[str] = None


class RelationshipResponse(BaseModel):
    id: str
    species_a_id: str
    species_b_id: str
    relationship_type: str
    description: Optional[str] = None
    evidence_url: Optional[str] = None
    created_at: datetime
    species_a_name: Optional[str] = None
    species_b_name: Optional[str] = None

    class Config:
        from_attributes = True
