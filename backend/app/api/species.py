from fastapi import APIRouter, Depends, HTTPException, Request, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from app.database import get_db
from app.api.deps import get_current_user
from app.services import species_service
from app.models.species import Species
from app.models.relationship import Relationship
from app.media import public_image_urls

router = APIRouter(prefix="/species", tags=["Species"])


@router.get("/featured")
def get_featured_species(request: Request, db: Session = Depends(get_db)):
    species = species_service.get_featured_species(db)
    if not species:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="No featured species found")
    return {
        "id": species.id, "scientific_name": species.scientific_name,
        "common_name": species.common_name, "common_name_zh": species.common_name_zh,
        "kingdom": species.kingdom, "conservation_status": species.conservation_status,
        "description": species.description, "habitat": species.habitat,
        "habitat_details": species.habitat_details,
        "geographic_range": species.geographic_range,
        "diet": species.diet, "behavior": species.behavior,
        "lifespan": species.lifespan,
        "image_urls": public_image_urls(request, species.image_urls),
        "latitude": species.latitude, "longitude": species.longitude,
        "observation_count": species.observation_count,
        "wikipedia_url": species.wikipedia_url,
        "wikipedia_summary": species.wikipedia_summary,
        "wikipedia_summary_zh": species.wikipedia_summary_zh,
    }


@router.get("/search")
def search_species(
    request: Request,
    q: str = Query(..., min_length=1),
    limit: int = 10,
    db: Session = Depends(get_db),
):
    results = species_service.search_species(db, q, limit)
    return [
        {
            "id": s.id, "scientific_name": s.scientific_name,
            "common_name": s.common_name, "common_name_zh": s.common_name_zh,
            "kingdom": s.kingdom, "conservation_status": s.conservation_status,
            "image_urls": public_image_urls(request, s.image_urls),
            "observation_count": s.observation_count,
        }
        for s in results
    ]


@router.get("/{species_id}")
def get_species_detail(
    species_id: str, request: Request, db: Session = Depends(get_db)
):
    species = species_service.get_species_detail(db, species_id)
    if not species:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Species not found")
    relationships = db.query(Relationship).filter(
        (Relationship.species_a_id == species_id) | (Relationship.species_b_id == species_id)
    ).all()
    return {
        "id": species.id, "scientific_name": species.scientific_name,
        "common_name": species.common_name, "common_name_zh": species.common_name_zh,
        "kingdom": species.kingdom, "phylum": species.phylum,
        "class_name": species.class_name, "order_name": species.order_name,
        "family": species.family, "genus": species.genus,
        "conservation_status": species.conservation_status,
        "description": species.description, "habitat": species.habitat,
        "habitat_details": species.habitat_details,
        "geographic_range": species.geographic_range,
        "diet": species.diet, "behavior": species.behavior,
        "lifespan": species.lifespan,
        "image_urls": public_image_urls(request, species.image_urls),
        "audio_url": species.audio_url,
        "latitude": species.latitude, "longitude": species.longitude,
        "observation_count": species.observation_count,
        "is_featured": species.is_featured,
        "wikipedia_url": species.wikipedia_url,
        "wikipedia_page_title": species.wikipedia_page_title,
        "wikipedia_revision_id": species.wikipedia_revision_id,
        "wikipedia_summary": species.wikipedia_summary,
        "wikipedia_summary_zh": species.wikipedia_summary_zh,
        "source_updated_at": species.source_updated_at.isoformat() if species.source_updated_at else None,
        "created_at": species.created_at.isoformat() if species.created_at else None,
        "updated_at": species.updated_at.isoformat() if species.updated_at else None,
        "relationships": [
            {
                "id": r.id, "relationship_type": r.relationship_type,
                "description": r.description,
                "other_species_id": r.species_b_id if r.species_a_id == species_id else r.species_a_id,
            }
            for r in relationships
        ],
    }


@router.get("/{species_id}/relationships")
def get_species_relationships(species_id: str, db: Session = Depends(get_db)):
    relationships = db.query(Relationship).filter(
        (Relationship.species_a_id == species_id) | (Relationship.species_b_id == species_id)
    ).all()
    result = []
    for r in relationships:
        other_id = r.species_b_id if r.species_a_id == species_id else r.species_a_id
        other = db.query(Species).filter(Species.id == other_id).first()
        result.append({
            "id": r.id, "relationship_type": r.relationship_type,
            "description": r.description, "evidence_url": r.evidence_url,
            "other_species_id": other_id,
            "other_species_name": other.common_name if other else None,
            "created_at": r.created_at.isoformat() if r.created_at else None,
        })
    return result


@router.get("/{species_id}/observations")
def get_species_observations(
    species_id: str, page: int = 1, page_size: int = 20,
    db: Session = Depends(get_db),
):
    items, total = species_service.get_species_observations(db, species_id, page, page_size)
    return {
        "items": [
            {
                "id": o.id, "user_id": o.user_id, "image_url": o.image_url,
                "latitude": o.latitude, "longitude": o.longitude, "address": o.address,
                "notes": o.notes, "confidence_score": o.confidence_score,
                "likes_count": o.likes_count, "created_at": o.created_at.isoformat() if o.created_at else None,
            }
            for o in items
        ],
        "total": total, "page": page, "page_size": page_size,
    }


@router.get("/{species_id}/nearby")
def get_nearby_species_observations(
    species_id: str, lat: float, lng: float, radius_km: float = 50,
    db: Session = Depends(get_db),
):
    items = species_service.get_nearby_species_observations(db, species_id, lat, lng, radius_km)
    return [
        {
            "id": o.id, "user_id": o.user_id, "image_url": o.image_url,
            "latitude": o.latitude, "longitude": o.longitude, "address": o.address,
            "notes": o.notes, "likes_count": o.likes_count,
            "created_at": o.created_at.isoformat() if o.created_at else None,
        }
        for o in items
    ]


@router.get("")
def list_species(
    request: Request,
    kingdom: Optional[str] = None,
    conservation_status: Optional[str] = None,
    search: Optional[str] = None,
    page: int = 1, page_size: int = 20,
    db: Session = Depends(get_db),
):
    items, total = species_service.list_species(db, kingdom, conservation_status, search, page, page_size)
    return {
        "items": [
            {
                "id": s.id, "scientific_name": s.scientific_name,
                "common_name": s.common_name, "common_name_zh": s.common_name_zh,
                "kingdom": s.kingdom, "conservation_status": s.conservation_status,
                "image_urls": public_image_urls(request, s.image_urls),
                "observation_count": s.observation_count,
                "is_featured": s.is_featured,
            }
            for s in items
        ],
        "total": total, "page": page, "page_size": page_size,
    }
