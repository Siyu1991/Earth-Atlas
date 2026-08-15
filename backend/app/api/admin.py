from __future__ import annotations

import json
import re
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from pydantic import BaseModel, Field
from sqlalchemy import func, or_
from sqlalchemy.orm import Session

from app.api.deps import require_admin
from app.database import get_db
from app.media import public_image_urls
from app.models.observation import Observation
from app.models.mission import Mission
from app.models.community import CommunityEvent, CommunityOrganization, EventHighlight, EventRegistration, EventScheduleItem, Topic
from app.models.species import Species
from app.models.species_enrichment import SpeciesEnrichmentStaging
from app.models.user import User
from app.schemas.species import SpeciesCreate


router = APIRouter(
    prefix="/admin",
    tags=["Admin"],
    dependencies=[Depends(require_admin)],
)
RESOURCE_PIC_ROOT = Path(__file__).resolve().parents[3] / "resource_pic"
RESOURCE_PIC_PREFIX = "/resource_pic/"
EDITABLE_SPECIES_FIELDS = {
    "scientific_name",
    "common_name",
    "common_name_zh",
    "kingdom",
    "category",
    "phylum",
    "class_name",
    "order_name",
    "family",
    "genus",
    "conservation_status",
    "description",
    "habitat",
    "habitat_details",
    "geographic_range",
    "diet",
    "behavior",
    "lifespan",
    "audio_url",
    "latitude",
    "longitude",
    "is_featured",
    "wikipedia_url",
    "wikipedia_summary",
    "wikipedia_summary_zh",
}


class SpeciesUpdate(BaseModel):
    scientific_name: str | None = None
    common_name: str | None = None
    common_name_zh: str | None = None
    kingdom: str | None = None
    category: str | None = None
    phylum: str | None = None
    class_name: str | None = None
    order_name: str | None = None
    family: str | None = None
    genus: str | None = None
    conservation_status: str | None = None
    description: str | None = None
    habitat: str | None = None
    habitat_details: dict[str, Any] | None = None
    geographic_range: str | None = None
    diet: str | None = None
    behavior: str | None = None
    lifespan: str | None = None
    audio_url: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    is_featured: bool | None = None
    wikipedia_url: str | None = None
    wikipedia_summary: str | None = None
    wikipedia_summary_zh: str | None = None


class MissionAdminPayload(BaseModel):
    title: str
    summary: str | None = None
    description: str | None = None
    image_url: str | None = None
    category: str = "other"
    scope_type: str = "national"
    region_label: str | None = None
    status: str = "draft"
    mission_type: str = "special"
    target_count: int = 10
    xp_reward: int = 100
    progress_percent: int = 0
    is_featured: bool = False
    is_long_term: bool = False
    start_date: datetime | None = None
    end_date: datetime | None = None
    organizer_name: str | None = None


class EventAdminPayload(BaseModel):
    title: str
    subtitle: str | None = None
    summary: str | None = None
    description: str | None = None
    cover_url: str | None = None
    city: str | None = None
    venue: str | None = None
    latitude: float | None = None
    longitude: float | None = None
    starts_at: datetime
    ends_at: datetime
    registration_deadline: datetime | None = None
    capacity: int | None = None
    status: str = "draft"
    event_type: str = "nature_observation"
    participation_mode: str = "offline"
    tags: list[str] = Field(default_factory=list)
    fee_amount: float = 0
    fee_note: str | None = None
    audience: str | None = None
    contact_text: str | None = None
    organization_id: str | None = None
    is_featured: bool = False
    schedule: list[dict[str, Any]] = Field(default_factory=list)
    highlights: list[dict[str, Any]] = Field(default_factory=list)


class TopicAdminPayload(BaseModel):
    name: str
    slug: str
    description: str | None = None
    cover_url: str | None = None
    is_featured: bool = True
    sort_order: int = 0


class OrganizationAdminPayload(BaseModel):
    name: str
    avatar_url: str | None = None
    summary: str | None = None
    is_verified: bool = False


class ObservationReviewPayload(BaseModel):
    status: str
    likes_count: int | None = None
    comments_count: int | None = None


class ObserverAdminPayload(BaseModel):
    display_name: str | None = None
    bio: str | None = None
    avatar_url: str | None = None
    cover_url: str | None = None
    location_name: str | None = None
    membership_title: str | None = None
    is_verified_observer: bool = False
    level: int | None = None
    xp: int | None = None
    latitude: float | None = None
    longitude: float | None = None


def _stored_urls(species: Species) -> list[str]:
    if isinstance(species.image_urls, list):
        return [str(value) for value in species.image_urls]
    if species.image_urls:
        return [str(species.image_urls)]
    return []


def _public_url(request: Request, stored_url: str) -> str:
    values = public_image_urls(request, [stored_url]) or [stored_url]
    return values[0]


def _local_image_path(stored_url: str) -> Path | None:
    if not stored_url.startswith(RESOURCE_PIC_PREFIX):
        return None
    relative = stored_url.removeprefix(RESOURCE_PIC_PREFIX)
    candidate = (RESOURCE_PIC_ROOT / relative).resolve()
    root = RESOURCE_PIC_ROOT.resolve()
    if not candidate.is_relative_to(root):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid local image path",
        )
    return candidate


def _read_metadata(image_path: Path | None, stored_url: str) -> dict[str, Any]:
    if image_path is None:
        return {}
    metadata_path = image_path.parent / "metadata.json"
    try:
        payload = json.loads(metadata_path.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return {}
    for item in payload.get("images") or []:
        if not isinstance(item, dict):
            continue
        if item.get("public_url") == stored_url or item.get("filename") == image_path.name:
            return item
    return {}


def _species_payload(request: Request, species: Species) -> dict[str, Any]:
    urls = _stored_urls(species)
    return {
        "id": species.id,
        "scientific_name": species.scientific_name,
        "common_name": species.common_name,
        "common_name_zh": species.common_name_zh,
        "kingdom": species.kingdom,
        "category": species.category,
        "phylum": species.phylum,
        "class_name": species.class_name,
        "order_name": species.order_name,
        "family": species.family,
        "genus": species.genus,
        "conservation_status": species.conservation_status,
        "description": species.description,
        "habitat": species.habitat,
        "habitat_details": species.habitat_details,
        "geographic_range": species.geographic_range,
        "diet": species.diet,
        "behavior": species.behavior,
        "lifespan": species.lifespan,
        "audio_url": species.audio_url,
        "latitude": species.latitude,
        "longitude": species.longitude,
        "observation_count": species.observation_count,
        "is_featured": species.is_featured,
        "wikipedia_url": species.wikipedia_url,
        "wikipedia_summary": species.wikipedia_summary,
        "wikipedia_summary_zh": species.wikipedia_summary_zh,
        "image_count": len(urls),
        "local_image_count": sum(url.startswith(RESOURCE_PIC_PREFIX) for url in urls),
        "image_urls": [_public_url(request, url) for url in urls],
        "created_at": species.created_at.isoformat() if species.created_at else None,
        "updated_at": species.updated_at.isoformat() if species.updated_at else None,
    }


@router.get("/dashboard")
def dashboard(db: Session = Depends(get_db)):
    kingdom_rows = db.query(Species.kingdom, func.count(Species.id)).group_by(
        Species.kingdom
    )
    species_rows = db.query(Species.image_urls).all()
    local_images = 0
    species_below_30 = 0
    for (image_urls,) in species_rows:
        urls = image_urls if isinstance(image_urls, list) else ([image_urls] if image_urls else [])
        local_images += sum(str(value).startswith(RESOURCE_PIC_PREFIX) for value in urls)
        species_below_30 += int(len(urls) < 30)
    return {
        "total_species": db.query(func.count(Species.id)).scalar() or 0,
        "total_observations": db.query(func.count(Observation.id)).scalar() or 0,
        "total_users": db.query(func.count(User.id)).scalar() or 0,
        "pending_enrichment": (
            db.query(func.count(SpeciesEnrichmentStaging.id))
            .filter(SpeciesEnrichmentStaging.status == "pending")
            .scalar()
            or 0
        ),
        "local_images": local_images,
        "species_below_30_images": species_below_30,
        "species_by_kingdom": {
            str(kingdom or "Unknown"): count for kingdom, count in kingdom_rows
        },
    }


@router.get("/species")
def list_admin_species(
    request: Request,
    search: str | None = None,
    kingdom: str | None = None,
    below_image_count: int | None = Query(default=None, ge=0),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=30, ge=1, le=100),
    db: Session = Depends(get_db),
):
    query = db.query(Species)
    if search:
        pattern = f"%{search.strip()}%"
        query = query.filter(
            or_(
                Species.scientific_name.ilike(pattern),
                Species.common_name.ilike(pattern),
                Species.common_name_zh.ilike(pattern),
            )
        )
    if kingdom:
        query = query.filter(Species.kingdom == kingdom)
    rows = query.order_by(Species.scientific_name).all()
    if below_image_count is not None:
        rows = [row for row in rows if len(_stored_urls(row)) < below_image_count]
    total = len(rows)
    start = (page - 1) * page_size
    items = [_species_payload(request, row) for row in rows[start : start + page_size]]
    return {"items": items, "total": total, "page": page, "page_size": page_size}


@router.post("/species", status_code=status.HTTP_201_CREATED)
def create_species(
    data: SpeciesCreate,
    request: Request,
    db: Session = Depends(get_db),
):
    existing = db.query(Species).filter(
        func.lower(Species.scientific_name) == data.scientific_name.strip().lower()
    ).first()
    if existing:
        raise HTTPException(status_code=409, detail="Scientific name already exists")
    values = data.model_dump()
    values["scientific_name"] = data.scientific_name.strip()
    values["common_name"] = data.common_name.strip()
    species = Species(**values)
    db.add(species)
    db.commit()
    db.refresh(species)
    return _species_payload(request, species)


@router.get("/species/{species_id}")
def get_admin_species(
    species_id: str,
    request: Request,
    db: Session = Depends(get_db),
):
    species = db.get(Species, species_id)
    if species is None:
        raise HTTPException(status_code=404, detail="Species not found")
    return _species_payload(request, species)


@router.put("/species/{species_id}")
def update_species(
    species_id: str,
    data: SpeciesUpdate,
    request: Request,
    db: Session = Depends(get_db),
):
    species = db.get(Species, species_id)
    if species is None:
        raise HTTPException(status_code=404, detail="Species not found")
    values = data.model_dump(exclude_unset=True)
    values = {key: value for key, value in values.items() if key in EDITABLE_SPECIES_FIELDS}
    if "scientific_name" in values and values["scientific_name"]:
        normalized = values["scientific_name"].strip()
        duplicate = db.query(Species).filter(
            Species.id != species_id,
            func.lower(Species.scientific_name) == normalized.lower(),
        ).first()
        if duplicate:
            raise HTTPException(status_code=409, detail="Scientific name already exists")
        values["scientific_name"] = normalized
    if "common_name" in values and values["common_name"]:
        values["common_name"] = values["common_name"].strip()
    for key, value in values.items():
        setattr(species, key, value)
    db.commit()
    db.refresh(species)
    return _species_payload(request, species)


@router.get("/species/{species_id}/images")
def list_species_images(
    species_id: str,
    request: Request,
    db: Session = Depends(get_db),
):
    species = db.get(Species, species_id)
    if species is None:
        raise HTTPException(status_code=404, detail="Species not found")
    items = []
    for index, stored_url in enumerate(_stored_urls(species)):
        image_path = _local_image_path(stored_url)
        metadata = _read_metadata(image_path, stored_url)
        items.append(
            {
                "index": index,
                "stored_url": stored_url,
                "url": _public_url(request, stored_url),
                "is_local": image_path is not None,
                "is_primary": index == 0,
                "source": metadata.get("source"),
                "source_tier": metadata.get("source_tier"),
                "creator": metadata.get("creator"),
                "license": metadata.get("license"),
                "license_url": metadata.get("license_url"),
                "source_url": metadata.get("source_url"),
                "quality": metadata.get("quality"),
                "downloaded_at": metadata.get("downloaded_at"),
            }
        )
    return {"items": items, "total": len(items)}


@router.post("/species/{species_id}/images/{image_index}/primary")
def set_primary_image(
    species_id: str,
    image_index: int,
    db: Session = Depends(get_db),
):
    species = db.get(Species, species_id)
    if species is None:
        raise HTTPException(status_code=404, detail="Species not found")
    urls = _stored_urls(species)
    if image_index < 0 or image_index >= len(urls):
        raise HTTPException(status_code=404, detail="Image not found")
    selected = urls.pop(image_index)
    urls.insert(0, selected)
    species.image_urls = urls
    db.commit()
    return {"status": "ok", "primary_url": selected, "image_count": len(urls)}


def _update_metadata_after_rejection(
    image_path: Path,
    stored_url: str,
    trash_path: Path,
) -> None:
    metadata_path = image_path.parent / "metadata.json"
    try:
        payload = json.loads(metadata_path.read_text(encoding="utf-8"))
    except (OSError, ValueError, TypeError):
        return
    kept = []
    rejected = list(payload.get("rejected_images") or [])
    for item in payload.get("images") or []:
        if not isinstance(item, dict):
            continue
        if item.get("public_url") == stored_url or item.get("filename") == image_path.name:
            item["rejected_reason"] = "manual_admin_rejection"
            item["rejected_at"] = datetime.now(timezone.utc).isoformat()
            item["trash_path"] = str(trash_path.relative_to(RESOURCE_PIC_ROOT))
            rejected.append(item)
        else:
            kept.append(item)
    payload["images"] = kept
    payload["rejected_images"] = rejected[-1000:]
    payload["quality_status"] = (
        "complete" if len(kept) >= int(payload.get("target_count") or 30) else "incomplete"
    )
    payload["updated_at"] = datetime.now(timezone.utc).isoformat()
    temporary = metadata_path.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    temporary.replace(metadata_path)


@router.delete("/species/{species_id}/images/{image_index}")
def reject_species_image(
    species_id: str,
    image_index: int,
    db: Session = Depends(get_db),
):
    species = db.get(Species, species_id)
    if species is None:
        raise HTTPException(status_code=404, detail="Species not found")
    urls = _stored_urls(species)
    if image_index < 0 or image_index >= len(urls):
        raise HTTPException(status_code=404, detail="Image not found")
    stored_url = urls.pop(image_index)
    image_path = _local_image_path(stored_url)
    trash_location = None
    if image_path is not None and image_path.is_file():
        safe_species = re.sub(r"[^A-Za-z0-9_-]+", "_", species.id)
        trash_dir = (RESOURCE_PIC_ROOT / ".trash" / safe_species).resolve()
        if not trash_dir.is_relative_to(RESOURCE_PIC_ROOT.resolve()):
            raise HTTPException(status_code=400, detail="Invalid trash path")
        trash_dir.mkdir(parents=True, exist_ok=True)
        timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        trash_path = trash_dir / f"{timestamp}_{image_path.name}"
        image_path.replace(trash_path)
        _update_metadata_after_rejection(image_path, stored_url, trash_path)
        trash_location = str(trash_path.relative_to(RESOURCE_PIC_ROOT))
    species.image_urls = urls or None
    db.commit()
    return {
        "status": "rejected",
        "removed_url": stored_url,
        "image_count": len(urls),
        "recoverable_from": trash_location,
    }


def _admin_mission(item: Mission) -> dict[str, Any]:
    names = ("id", "title", "summary", "description", "image_url", "category", "scope_type", "region_label", "status", "mission_type", "target_count", "xp_reward", "progress_percent", "is_featured", "is_long_term", "participants_count", "records_count", "covered_regions_count", "organizer_name", "start_date", "end_date", "created_at", "updated_at")
    return {name: getattr(item, name) for name in names}


@router.get("/missions")
def admin_list_missions(search: str | None = None, status_filter: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Mission)
    if search: query = query.filter(Mission.title.ilike(f"%{search.strip()}%"))
    if status_filter: query = query.filter(Mission.status == status_filter)
    items = query.order_by(Mission.created_at.desc()).all()
    return {"items": [_admin_mission(item) for item in items], "total": len(items)}


@router.post("/missions", status_code=201)
def admin_create_mission(data: MissionAdminPayload, db: Session = Depends(get_db)):
    values = data.model_dump(); values["id"] = str(uuid.uuid4()); values["slug"] = f"mission-{values['id'][:8]}"; values["is_active"] = data.status not in {"archived", "completed"}
    mission = Mission(**values); db.add(mission); db.commit(); db.refresh(mission)
    return _admin_mission(mission)


@router.put("/missions/{mission_id}")
def admin_update_mission(mission_id: str, data: MissionAdminPayload, db: Session = Depends(get_db)):
    mission = db.get(Mission, mission_id)
    if not mission: raise HTTPException(status_code=404, detail="自然任务不存在")
    for key, value in data.model_dump().items(): setattr(mission, key, value)
    mission.is_active = data.status not in {"archived", "completed"}; db.commit(); db.refresh(mission)
    return _admin_mission(mission)


@router.delete("/missions/{mission_id}", status_code=204)
def admin_archive_mission(mission_id: str, db: Session = Depends(get_db)):
    mission = db.get(Mission, mission_id)
    if not mission: raise HTTPException(status_code=404, detail="自然任务不存在")
    mission.status = "archived"; mission.is_active = False; db.commit()


def _admin_event(item: CommunityEvent) -> dict[str, Any]:
    return {"id": item.id, "title": item.title, "subtitle": item.subtitle, "summary": item.summary, "description": item.description, "cover_url": item.cover_url, "city": item.city, "venue": item.venue, "latitude": float(item.latitude) if item.latitude is not None else None, "longitude": float(item.longitude) if item.longitude is not None else None, "starts_at": item.starts_at, "ends_at": item.ends_at, "registration_deadline": item.registration_deadline, "capacity": item.capacity, "registrations_count": item.registrations_count, "favorites_count": item.favorites_count, "status": item.status, "event_type": item.event_type, "participation_mode": item.participation_mode, "tags": item.tags or [], "fee_amount": float(item.fee_amount or 0), "fee_note": item.fee_note, "audience": item.audience, "contact_text": item.contact_text, "is_featured": item.is_featured, "schedule": [{"time_label": row.time_label, "title": row.title, "description": row.description, "icon_key": row.icon_key, "sort_order": row.sort_order} for row in item.schedule_items], "highlights": [{"title": row.title, "description": row.description, "icon_key": row.icon_key, "sort_order": row.sort_order} for row in item.highlights]}


@router.get("/events")
def admin_list_events(search: str | None = None, status_filter: str | None = None, db: Session = Depends(get_db)):
    query = db.query(CommunityEvent)
    if search: query = query.filter(CommunityEvent.title.ilike(f"%{search.strip()}%"))
    if status_filter: query = query.filter(CommunityEvent.status == status_filter)
    items = query.order_by(CommunityEvent.starts_at.desc()).all()
    return {"items": [_admin_event(item) for item in items], "total": len(items)}


def _replace_event_children(db: Session, event: CommunityEvent, data: EventAdminPayload) -> None:
    event.schedule_items.clear(); event.highlights.clear(); db.flush()
    for index, row in enumerate(data.schedule): event.schedule_items.append(EventScheduleItem(id=str(uuid.uuid4()), time_label=str(row.get("time_label", "")), title=str(row.get("title", "")), description=row.get("description"), icon_key=row.get("icon_key"), sort_order=index))
    for index, row in enumerate(data.highlights): event.highlights.append(EventHighlight(id=str(uuid.uuid4()), title=str(row.get("title", "")), description=row.get("description"), icon_key=row.get("icon_key"), sort_order=index))


@router.post("/events", status_code=201)
def admin_create_event(data: EventAdminPayload, db: Session = Depends(get_db)):
    values = data.model_dump(exclude={"schedule", "highlights"}); event = CommunityEvent(id=str(uuid.uuid4()), **values)
    db.add(event); db.flush(); _replace_event_children(db, event, data); db.commit(); db.refresh(event)
    return _admin_event(event)


@router.put("/events/{event_id}")
def admin_update_event(event_id: str, data: EventAdminPayload, db: Session = Depends(get_db)):
    event = db.get(CommunityEvent, event_id)
    if not event: raise HTTPException(status_code=404, detail="活动不存在")
    for key, value in data.model_dump(exclude={"schedule", "highlights"}).items(): setattr(event, key, value)
    _replace_event_children(db, event, data); db.commit(); db.refresh(event)
    return _admin_event(event)


@router.delete("/events/{event_id}", status_code=204)
def admin_cancel_event(event_id: str, db: Session = Depends(get_db)):
    event = db.get(CommunityEvent, event_id)
    if not event: raise HTTPException(status_code=404, detail="活动不存在")
    event.status = "cancelled"; db.commit()


@router.get("/events/{event_id}/registrations")
def admin_event_registrations(event_id: str, db: Session = Depends(get_db)):
    rows = db.query(EventRegistration).filter(EventRegistration.event_id == event_id).order_by(EventRegistration.registered_at.desc()).all()
    return {"items": [{"id": row.id, "user_id": row.user_id, "status": row.status, "registered_at": row.registered_at} for row in rows], "total": len(rows)}


@router.post("/topics", status_code=201)
def admin_create_topic(data: TopicAdminPayload, db: Session = Depends(get_db)):
    topic = db.query(Topic).filter((Topic.slug == data.slug) | (Topic.name == data.name)).first()
    if topic:
        for key, value in data.model_dump().items(): setattr(topic, key, value)
    else:
        topic = Topic(id=str(uuid.uuid4()), **data.model_dump()); db.add(topic)
    db.commit(); db.refresh(topic)
    return {"id": topic.id, "name": topic.name, "slug": topic.slug}


@router.post("/organizations", status_code=201)
def admin_create_organization(data: OrganizationAdminPayload, db: Session = Depends(get_db)):
    organization = db.query(CommunityOrganization).filter(CommunityOrganization.name == data.name).first()
    if organization:
        for key, value in data.model_dump().items(): setattr(organization, key, value)
    else:
        organization = CommunityOrganization(id=str(uuid.uuid4()), **data.model_dump()); db.add(organization)
    db.commit(); db.refresh(organization)
    return {"id": organization.id, "name": organization.name, "is_verified": organization.is_verified}


@router.patch("/observations/{observation_id}/verify")
def admin_verify_observation(observation_id: str, data: ObservationReviewPayload, db: Session = Depends(get_db)):
    if data.status not in {"pending", "confirmed", "rejected"}: raise HTTPException(status_code=422, detail="无效鉴定状态")
    observation = db.get(Observation, observation_id)
    if not observation: raise HTTPException(status_code=404, detail="观察记录不存在")
    observation.verification_status = data.status
    observation.verified_at = datetime.now(timezone.utc).replace(tzinfo=None) if data.status == "confirmed" else None
    if data.likes_count is not None: observation.likes_count = max(0, data.likes_count)
    if data.comments_count is not None: observation.comments_count = max(0, data.comments_count)
    db.commit(); return {"id": observation.id, "verification_status": observation.verification_status}


@router.patch("/users/{user_id}/observer-profile")
def admin_update_observer(user_id: str, data: ObserverAdminPayload, db: Session = Depends(get_db)):
    user = db.get(User, user_id)
    if not user: raise HTTPException(status_code=404, detail="用户不存在")
    for key, value in data.model_dump(exclude_unset=True).items(): setattr(user, key, value)
    db.commit(); db.refresh(user)
    return {"id": user.id, "display_name": user.display_name, "is_verified_observer": user.is_verified_observer}
