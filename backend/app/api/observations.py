from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from math import asin, cos, radians, sin, sqrt
from app.database import get_db
from app.api.deps import require_user, get_current_user
from app.models.user import User
from app.schemas.observation import ObservationCreate, ObservationUpdate, ObservationResponse
from app.services import observation_service

router = APIRouter(prefix="/observations", tags=["Observations"])


@router.get("/nearby")
def get_nearby(
    lat: float = Query(...), lng: float = Query(...),
    radius_km: float = 10, limit: int = 20,
    db: Session = Depends(get_db),
):
    items = observation_service.get_nearby_observations(db, lat, lng, radius_km, limit)
    result = []
    for o in items:
        species = o.species
        user = o.user
        post = next((item for item in o.posts if item.status == "published"), None)
        dlat = radians(o.latitude - lat); dlng = radians(o.longitude - lng)
        a = sin(dlat / 2) ** 2 + cos(radians(lat)) * cos(radians(o.latitude)) * sin(dlng / 2) ** 2
        result.append({
            "id": o.id, "user_id": o.user_id, "species_id": o.species_id,
            "post_id": post.id if post else None,
            "image_url": o.image_url, "latitude": o.latitude, "longitude": o.longitude,
            "address": o.address, "notes": o.notes,
            "confidence_score": o.confidence_score,
            "likes_count": o.likes_count, "comments_count": o.comments_count,
            "verification_status": o.verification_status,
            "distance_km": round(6371 * 2 * asin(sqrt(a)), 3),
            "species": ({"id": species.id, "name": species.common_name_zh or species.common_name or species.scientific_name, "scientific_name": species.scientific_name, "category": species.category} if species else None),
            "observer": ({"id": user.id, "name": user.display_name or user.username, "avatar_url": user.avatar_url, "level": user.level} if user else None),
            "created_at": o.created_at.isoformat() if o.created_at else None,
        })
    return result


@router.get("/feed")
def get_feed(page: int = 1, page_size: int = 20, db: Session = Depends(get_db)):
    items = observation_service.get_feed(db, page, page_size)
    return [
        {
            "id": o.id, "user_id": o.user_id, "species_id": o.species_id,
            "image_url": o.image_url, "latitude": o.latitude, "longitude": o.longitude,
            "address": o.address, "notes": o.notes,
            "confidence_score": o.confidence_score,
            "likes_count": o.likes_count, "comments_count": o.comments_count,
            "created_at": o.created_at.isoformat() if o.created_at else None,
        }
        for o in items
    ]


@router.get("/{observation_id}")
def get_observation(observation_id: str, db: Session = Depends(get_db)):
    obs = observation_service.get_observation(db, observation_id)
    if not obs:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Observation not found")
    return {
        "id": obs.id, "user_id": obs.user_id, "species_id": obs.species_id,
        "image_url": obs.image_url, "latitude": obs.latitude, "longitude": obs.longitude,
        "address": obs.address, "notes": obs.notes,
        "confidence_score": obs.confidence_score,
        "ai_identified": obs.ai_identified,
        "identified_species_name": obs.identified_species_name,
        "weather": obs.weather, "temperature": obs.temperature,
        "likes_count": obs.likes_count, "comments_count": obs.comments_count,
        "created_at": obs.created_at.isoformat() if obs.created_at else None,
    }


@router.post("", response_model=ObservationResponse, status_code=status.HTTP_201_CREATED)
def create_observation(data: ObservationCreate, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    obs = observation_service.create_observation(
        db, current_user.id,
        species_id=data.species_id, image_url=data.image_url,
        latitude=data.latitude, longitude=data.longitude,
        address=data.address, notes=data.notes,
        confidence_score=data.confidence_score,
        ai_identified=data.ai_identified,
        identified_species_name=data.identified_species_name,
        weather=data.weather, temperature=data.temperature,
        altitude_m=data.altitude_m,
        horizontal_accuracy_m=data.horizontal_accuracy_m,
        location_source=data.location_source,
        location_captured_at=data.location_captured_at,
    )
    return obs


@router.put("/{observation_id}", response_model=ObservationResponse)
def update_observation(
    observation_id: str, data: ObservationUpdate,
    current_user: User = Depends(require_user), db: Session = Depends(get_db),
):
    obs = observation_service.update_observation(
        db, observation_id, current_user.id,
        species_id=data.species_id, notes=data.notes, address=data.address,
    )
    if not obs:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Observation not found or not owned by user")
    return obs


@router.delete("/{observation_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_observation(observation_id: str, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    success = observation_service.delete_observation(db, observation_id, current_user.id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Observation not found or not owned by user")
    return None


@router.post("/{observation_id}/like")
def toggle_like(observation_id: str, db: Session = Depends(get_db)):
    success = observation_service.toggle_like_observation(db, observation_id)
    if not success:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Observation not found")
    obs = observation_service.get_observation(db, observation_id)
    return {"likes_count": obs.likes_count}


@router.get("")
def list_observations(
    user_id: Optional[str] = None,
    species_id: Optional[str] = None,
    page: int = 1, page_size: int = 20,
    db: Session = Depends(get_db),
):
    items, total = observation_service.list_observations(db, user_id, species_id, page, page_size)
    return {
        "items": [
            {
                "id": o.id, "user_id": o.user_id, "species_id": o.species_id,
                "image_url": o.image_url, "latitude": o.latitude, "longitude": o.longitude,
                "address": o.address, "notes": o.notes,
                "confidence_score": o.confidence_score,
                "likes_count": o.likes_count, "comments_count": o.comments_count,
                "created_at": o.created_at.isoformat() if o.created_at else None,
            }
            for o in items
        ],
        "total": total, "page": page, "page_size": page_size,
    }
