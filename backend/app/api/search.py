from fastapi import APIRouter, Depends, Query, Request
from sqlalchemy.orm import Session
from sqlalchemy import or_
from app.database import get_db
from app.models.species import Species
from app.models.observation import Observation
from app.models.user import User
from app.media import public_image_urls

router = APIRouter(prefix="/search", tags=["Search"])


@router.get("")
def global_search(
    request: Request,
    q: str = Query(..., min_length=1),
    limit: int = 10,
    db: Session = Depends(get_db),
):
    pattern = f"%{q}%"

    species = (
        db.query(Species)
        .filter(
            or_(
                Species.common_name.ilike(pattern),
                Species.common_name_zh.ilike(pattern),
                Species.scientific_name.ilike(pattern),
            )
        )
        .limit(limit)
        .all()
    )

    observations = (
        db.query(Observation)
        .filter(
            or_(
                Observation.notes.ilike(pattern),
                Observation.identified_species_name.ilike(pattern),
                Observation.address.ilike(pattern),
            )
        )
        .limit(limit)
        .all()
    )

    users = (
        db.query(User)
        .filter(
            or_(
                User.username.ilike(pattern),
                User.display_name.ilike(pattern),
            )
        )
        .limit(limit)
        .all()
    )

    return {
        "species": [
            {
                "id": s.id, "type": "species",
                "scientific_name": s.scientific_name,
                "common_name": s.common_name,
                "conservation_status": s.conservation_status,
                "image_urls": public_image_urls(request, s.image_urls),
            }
            for s in species
        ],
        "observations": [
            {
                "id": o.id, "type": "observation",
                "notes": o.notes[:100] if o.notes else None,
                "latitude": o.latitude, "longitude": o.longitude,
                "address": o.address,
                "created_at": o.created_at.isoformat() if o.created_at else None,
            }
            for o in observations
        ],
        "users": [
            {
                "id": u.id, "type": "user",
                "username": u.username,
                "display_name": u.display_name,
                "avatar_url": u.avatar_url,
                "level": u.level,
            }
            for u in users
        ],
    }
