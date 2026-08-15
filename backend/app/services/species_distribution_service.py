import math
from typing import List, Optional, Tuple

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.species import Species
from app.models.species_distribution import SpeciesDistribution


VERIFICATION_STATUSES = {"unverified", "verified", "expert_verified", "rejected"}


def _require_species(db: Session, species_id: str) -> None:
    if not db.query(Species.id).filter(Species.id == species_id).first():
        raise ValueError("物种不存在")


def _validate(data: dict) -> None:
    latitude = data.get("latitude")
    longitude = data.get("longitude")
    if latitude is not None and not -90 <= float(latitude) <= 90:
        raise ValueError("纬度必须在 -90 到 90 之间")
    if longitude is not None and not -180 <= float(longitude) <= 180:
        raise ValueError("经度必须在 -180 到 180 之间")
    if data.get("radius_km") is not None and float(data["radius_km"]) < 0:
        raise ValueError("覆盖半径不能小于 0")
    if data.get("accuracy_meters") is not None and int(data["accuracy_meters"]) < 0:
        raise ValueError("坐标精度不能小于 0")
    for key in ("valid_from_month", "valid_to_month"):
        if data.get(key) is not None and not 1 <= int(data[key]) <= 12:
            raise ValueError(f"{key} 必须在 1 到 12 之间")
    if data.get("elevation_min_m") is not None and data.get("elevation_max_m") is not None:
        if float(data["elevation_min_m"]) > float(data["elevation_max_m"]):
            raise ValueError("最低海拔不能高于最高海拔")
    if "verification_status" in data and data["verification_status"] not in VERIFICATION_STATUSES:
        raise ValueError("不支持的分布验证状态")


def list_species_distributions(
    db: Session,
    species_id: str,
    verification_status: Optional[str] = None,
) -> List[SpeciesDistribution]:
    query = db.query(SpeciesDistribution).filter(SpeciesDistribution.species_id == species_id)
    if verification_status:
        query = query.filter(SpeciesDistribution.verification_status == verification_status)
    return query.order_by(SpeciesDistribution.country_code, SpeciesDistribution.region_name).all()


def get_species_distribution(db: Session, distribution_id: str) -> Optional[SpeciesDistribution]:
    return db.query(SpeciesDistribution).filter(SpeciesDistribution.id == distribution_id).first()


def create_species_distribution(db: Session, species_id: str, **data) -> SpeciesDistribution:
    _require_species(db, species_id)
    _validate(data)
    distribution = SpeciesDistribution(species_id=species_id, **data)
    db.add(distribution)
    try:
        db.commit()
        db.refresh(distribution)
        return distribution
    except Exception:
        db.rollback()
        raise


def update_species_distribution(db: Session, distribution_id: str, **data) -> Optional[SpeciesDistribution]:
    distribution = get_species_distribution(db, distribution_id)
    if not distribution:
        return None
    merged = {"elevation_min_m": distribution.elevation_min_m, "elevation_max_m": distribution.elevation_max_m, **data}
    _validate(merged)
    for key, value in data.items():
        if hasattr(distribution, key):
            setattr(distribution, key, value)
    try:
        db.commit()
        db.refresh(distribution)
        return distribution
    except Exception:
        db.rollback()
        raise


def delete_species_distribution(db: Session, distribution_id: str) -> bool:
    distribution = get_species_distribution(db, distribution_id)
    if not distribution:
        return False
    db.delete(distribution)
    db.commit()
    return True


def find_nearby_species_distributions(
    db: Session,
    latitude: float,
    longitude: float,
    radius_km: float = 50,
    limit: int = 100,
    verified_only: bool = True,
) -> List[Tuple[SpeciesDistribution, float]]:
    _validate({"latitude": latitude, "longitude": longitude, "radius_km": radius_km})
    lat_delta = radius_km / 111.0
    lng_delta = radius_km / (111.0 * max(abs(math.cos(math.radians(latitude))), 0.01))
    distance_m = func.ST_Distance_Sphere(
        func.POINT(SpeciesDistribution.longitude, SpeciesDistribution.latitude),
        func.POINT(longitude, latitude),
    )
    query = db.query(SpeciesDistribution, distance_m.label("distance_m")).filter(
        SpeciesDistribution.latitude.between(latitude - lat_delta, latitude + lat_delta),
        SpeciesDistribution.longitude.between(longitude - lng_delta, longitude + lng_delta),
        distance_m <= radius_km * 1000,
    )
    if verified_only:
        query = query.filter(SpeciesDistribution.verification_status.in_(("verified", "expert_verified")))
    rows = query.order_by(distance_m).limit(limit).all()
    return [(distribution, float(distance) / 1000.0) for distribution, distance in rows]
