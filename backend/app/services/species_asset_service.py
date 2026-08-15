from typing import List, Optional

from sqlalchemy.orm import Session

from app.models.species import Species
from app.models.species_asset import SpeciesAsset


ASSET_TYPES = {"specimen", "habitat", "behavior", "anatomy", "lifecycle", "editorial"}
REVIEW_STATUSES = {"pending", "in_review", "approved", "needs_revision", "rejected"}


def _require_species(db: Session, species_id: str) -> None:
    if not db.query(Species.id).filter(Species.id == species_id).first():
        raise ValueError("物种不存在")


def _validate(data: dict) -> None:
    if "asset_type" in data and data["asset_type"] not in ASSET_TYPES:
        raise ValueError("不支持的资源场景类型")
    if "review_status" in data and data["review_status"] not in REVIEW_STATUSES:
        raise ValueError("不支持的审核状态")
    for key in ("scientific_accuracy_score", "style_consistency_score"):
        value = data.get(key)
        if value is not None and not 0 <= float(value) <= 100:
            raise ValueError(f"{key} 必须在 0 到 100 之间")
    for key in ("width", "height"):
        if key in data and int(data[key]) <= 0:
            raise ValueError(f"{key} 必须大于 0")


def list_species_assets(
    db: Session,
    species_id: str,
    asset_type: Optional[str] = None,
    review_status: Optional[str] = None,
    approved_only: bool = False,
) -> List[SpeciesAsset]:
    query = db.query(SpeciesAsset).filter(SpeciesAsset.species_id == species_id)
    if asset_type:
        query = query.filter(SpeciesAsset.asset_type == asset_type)
    if approved_only:
        query = query.filter(SpeciesAsset.review_status == "approved")
    elif review_status:
        query = query.filter(SpeciesAsset.review_status == review_status)
    return query.order_by(SpeciesAsset.is_primary.desc(), SpeciesAsset.sort_order, SpeciesAsset.created_at).all()


def get_species_asset(db: Session, asset_id: str) -> Optional[SpeciesAsset]:
    return db.query(SpeciesAsset).filter(SpeciesAsset.id == asset_id).first()


def create_species_asset(db: Session, species_id: str, **data) -> SpeciesAsset:
    _require_species(db, species_id)
    _validate(data)
    make_primary = bool(data.get("is_primary"))
    try:
        if make_primary:
            db.query(SpeciesAsset).filter(SpeciesAsset.species_id == species_id, SpeciesAsset.is_primary.is_(True)).update({"is_primary": False})
        asset = SpeciesAsset(species_id=species_id, **data)
        db.add(asset)
        db.commit()
        db.refresh(asset)
        return asset
    except Exception:
        db.rollback()
        raise


def update_species_asset(db: Session, asset_id: str, **data) -> Optional[SpeciesAsset]:
    asset = get_species_asset(db, asset_id)
    if not asset:
        return None
    _validate(data)
    try:
        if data.get("is_primary"):
            db.query(SpeciesAsset).filter(SpeciesAsset.species_id == asset.species_id, SpeciesAsset.id != asset.id, SpeciesAsset.is_primary.is_(True)).update({"is_primary": False})
        for key, value in data.items():
            if hasattr(asset, key):
                setattr(asset, key, value)
        db.commit()
        db.refresh(asset)
        return asset
    except Exception:
        db.rollback()
        raise


def set_primary_asset(db: Session, species_id: str, asset_id: str) -> Optional[SpeciesAsset]:
    asset = db.query(SpeciesAsset).filter(SpeciesAsset.id == asset_id, SpeciesAsset.species_id == species_id).first()
    if not asset:
        return None
    try:
        db.query(SpeciesAsset).filter(SpeciesAsset.species_id == species_id, SpeciesAsset.is_primary.is_(True)).update({"is_primary": False})
        asset.is_primary = True
        db.commit()
        db.refresh(asset)
        return asset
    except Exception:
        db.rollback()
        raise


def delete_species_asset(db: Session, asset_id: str) -> bool:
    asset = get_species_asset(db, asset_id)
    if not asset:
        return False
    db.delete(asset)
    db.commit()
    return True
