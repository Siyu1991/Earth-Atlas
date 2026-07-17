from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func, or_
from app.models.observation import Observation
from app.models.species import Species
from app.models.user import User


def list_observations(
    db: Session,
    user_id: Optional[str] = None,
    species_id: Optional[str] = None,
    page: int = 1,
    page_size: int = 20,
) -> Tuple[List[Observation], int]:
    query = db.query(Observation)
    if user_id:
        query = query.filter(Observation.user_id == user_id)
    if species_id:
        query = query.filter(Observation.species_id == species_id)
    total = query.count()
    items = query.order_by(Observation.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    return items, total


def get_observation(db: Session, observation_id: str) -> Optional[Observation]:
    return db.query(Observation).filter(Observation.id == observation_id).first()


def create_observation(db: Session, user_id: str, **kwargs) -> Observation:
    observation = Observation(user_id=user_id, **kwargs)
    db.add(observation)
    if kwargs.get("species_id"):
        species = db.query(Species).filter(Species.id == kwargs["species_id"]).first()
        if species:
            species.observation_count += 1
    user = db.query(User).filter(User.id == user_id).first()
    if user:
        user.total_observations += 1
    db.commit()
    db.refresh(observation)
    return observation


def update_observation(db: Session, observation_id: str, user_id: str, **kwargs) -> Optional[Observation]:
    obs = db.query(Observation).filter(
        Observation.id == observation_id, Observation.user_id == user_id
    ).first()
    if not obs:
        return None
    for key, value in kwargs.items():
        if value is not None:
            setattr(obs, key, value)
    db.commit()
    db.refresh(obs)
    return obs


def delete_observation(db: Session, observation_id: str, user_id: str) -> bool:
    obs = db.query(Observation).filter(
        Observation.id == observation_id, Observation.user_id == user_id
    ).first()
    if not obs:
        return False
    db.delete(obs)
    db.commit()
    return True


def get_nearby_observations(
    db: Session, lat: float, lng: float, radius_km: float = 10, limit: int = 20
) -> List[Observation]:
    lat_range = radius_km / 111.0
    lng_range = radius_km / (111.0 * max(abs(lat * 0.01745), 0.01))
    return (
        db.query(Observation)
        .filter(
            Observation.latitude.between(lat - lat_range, lat + lat_range),
            Observation.longitude.between(lng - lng_range, lng + lng_range),
        )
        .order_by(
            func.pow(Observation.latitude - lat, 2) + func.pow(Observation.longitude - lng, 2)
        )
        .limit(limit)
        .all()
    )


def toggle_like_observation(db: Session, observation_id: str) -> bool:
    obs = db.query(Observation).filter(Observation.id == observation_id).first()
    if not obs:
        return False
    obs.likes_count += 1
    db.commit()
    return True


def get_feed(db: Session, page: int = 1, page_size: int = 20) -> List[Observation]:
    return (
        db.query(Observation)
        .order_by(Observation.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
        .all()
    )
