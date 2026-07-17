from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import or_, func
from app.models.species import Species
from app.models.observation import Observation


def list_species(
    db: Session,
    kingdom: Optional[str] = None,
    conservation_status: Optional[str] = None,
    search: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
) -> Tuple[List[Species], int]:
    query = db.query(Species)
    if kingdom:
        query = query.filter(Species.kingdom == kingdom)
    if conservation_status:
        query = query.filter(Species.conservation_status == conservation_status)
    if search:
        pattern = f"%{search}%"
        query = query.filter(
            or_(
                Species.common_name.ilike(pattern),
                Species.common_name_zh.ilike(pattern),
                Species.scientific_name.ilike(pattern),
                Species.family.ilike(pattern),
                Species.genus.ilike(pattern),
            )
        )
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return items, total


def get_species_detail(db: Session, species_id: str) -> Optional[Species]:
    return db.query(Species).filter(Species.id == species_id).first()


def get_featured_species(db: Session) -> Optional[Species]:
    featured = db.query(Species).filter(Species.is_featured == True).all()
    if not featured:
        featured = db.query(Species).order_by(func.random()).limit(1).all()
    if featured:
        from datetime import date
        idx = date.today().toordinal() % len(featured)
        return featured[idx]
    return None


def search_species(db: Session, query: str, limit: int = 10) -> List[Species]:
    pattern = f"%{query}%"
    return (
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


def get_species_observations(
    db: Session, species_id: str, page: int = 1, page_size: int = 20
) -> Tuple[List[Observation], int]:
    query = db.query(Observation).filter(Observation.species_id == species_id)
    total = query.count()
    items = query.order_by(Observation.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    return items, total


def get_nearby_species_observations(
    db: Session, species_id: str, lat: float, lng: float, radius_km: float = 50, limit: int = 10
) -> List[Observation]:
    lat_range = radius_km / 111.0
    lng_range = radius_km / (111.0 * max(abs(lat * 0.01745), 0.01))
    return (
        db.query(Observation)
        .filter(
            Observation.species_id == species_id,
            Observation.latitude.between(lat - lat_range, lat + lat_range),
            Observation.longitude.between(lng - lng_range, lng + lng_range),
        )
        .order_by(
            func.pow(Observation.latitude - lat, 2) + func.pow(Observation.longitude - lng, 2)
        )
        .limit(limit)
        .all()
    )
