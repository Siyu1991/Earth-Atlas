from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class SpeciesCreate(BaseModel):
    scientific_name: str
    common_name: str
    common_name_zh: Optional[str] = None
    kingdom: str = "Animalia"
    phylum: Optional[str] = None
    class_name: Optional[str] = None
    order_name: Optional[str] = None
    family: Optional[str] = None
    genus: Optional[str] = None
    conservation_status: str = "LC"
    description: Optional[str] = None
    habitat: Optional[str] = None
    habitat_details: Optional[dict] = None
    geographic_range: Optional[str] = None
    diet: Optional[str] = None
    behavior: Optional[str] = None
    lifespan: Optional[str] = None
    image_urls: Optional[list] = None
    audio_url: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    wikipedia_url: Optional[str] = None
    wikipedia_page_title: Optional[str] = None
    wikipedia_revision_id: Optional[int] = None
    wikipedia_summary: Optional[str] = None
    wikipedia_summary_zh: Optional[str] = None
    source_updated_at: Optional[datetime] = None


class SpeciesResponse(BaseModel):
    id: str
    scientific_name: str
    common_name: str
    common_name_zh: Optional[str] = None
    kingdom: str
    phylum: Optional[str] = None
    class_name: Optional[str] = None
    order_name: Optional[str] = None
    family: Optional[str] = None
    genus: Optional[str] = None
    conservation_status: str
    description: Optional[str] = None
    habitat: Optional[str] = None
    habitat_details: Optional[dict] = None
    geographic_range: Optional[str] = None
    diet: Optional[str] = None
    behavior: Optional[str] = None
    lifespan: Optional[str] = None
    image_urls: Optional[list] = None
    audio_url: Optional[str] = None
    latitude: Optional[float] = None
    longitude: Optional[float] = None
    observation_count: int = 0
    is_featured: bool = False
    wikipedia_url: Optional[str] = None
    wikipedia_page_title: Optional[str] = None
    wikipedia_revision_id: Optional[int] = None
    wikipedia_summary: Optional[str] = None
    wikipedia_summary_zh: Optional[str] = None
    source_updated_at: Optional[datetime] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class SpeciesList(BaseModel):
    items: List[SpeciesResponse]
    total: int
    page: int
    page_size: int
