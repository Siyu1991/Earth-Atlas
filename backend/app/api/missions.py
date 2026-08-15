import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from app.api.deps import get_current_user, require_user
from app.database import get_db
from app.models.mission import Mission, UserMission
from app.models.user import User
from app.schemas.mission import MissionProgress

router = APIRouter(prefix="/missions", tags=["Missions"])


def serialize_mission(mission: Mission, user_mission: UserMission | None = None) -> dict:
    labels = {"draft": "草稿", "upcoming": "即将开始", "active": "进行中", "completed": "已完成", "archived": "已归档"}
    return {
        "id": mission.id, "slug": mission.slug, "title": mission.title,
        "summary": mission.summary or mission.description, "description": mission.description,
        "image_url": mission.image_url, "mission_type": mission.mission_type,
        "category": mission.category, "scope_type": mission.scope_type, "region_label": mission.region_label,
        "status": mission.status, "status_text": labels.get(mission.status, mission.status),
        "is_featured": mission.is_featured, "is_long_term": mission.is_long_term,
        "target_count": mission.target_count, "xp_reward": mission.xp_reward,
        "participants_count": mission.participants_count, "records_count": mission.records_count,
        "covered_regions_count": mission.covered_regions_count,
        "progress_percent": max(0, min(100, mission.progress_percent or 0)),
        "organizer_name": mission.organizer_name,
        "start_date": mission.start_date.isoformat() if mission.start_date else None,
        "end_date": mission.end_date.isoformat() if mission.end_date else None,
        "is_active": mission.is_active, "user_progress": user_mission.progress if user_mission else None,
        "user_status": user_mission.status if user_mission else None,
        "created_at": mission.created_at.isoformat() if mission.created_at else None,
        "updated_at": mission.updated_at.isoformat() if mission.updated_at else None,
    }


def _progress(db: Session, user_id: str | None, ids: list[str]) -> dict[str, UserMission]:
    if not user_id or not ids: return {}
    rows = db.query(UserMission).filter(UserMission.user_id == user_id, UserMission.mission_id.in_(ids)).all()
    return {row.mission_id: row for row in rows}


@router.get("")
def list_missions(tab: str = Query("active", pattern="^(active|completed|all)$"), category: str = "all", current_user: User | None = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(Mission)
    if tab == "active": query = query.filter(Mission.status.in_(["active", "upcoming"]), Mission.is_active.is_(True))
    elif tab == "completed": query = query.filter(Mission.status == "completed")
    if category not in {"all", "more"}: query = query.filter(Mission.category == category)
    rows = query.order_by(Mission.is_featured.desc(), Mission.created_at.desc()).all()
    joined = _progress(db, current_user.id if current_user else None, [item.id for item in rows])
    return {"items": [serialize_mission(item, joined.get(item.id)) for item in rows], "total": len(rows)}


@router.get("/home")
def mission_home(tab: str = Query("active", pattern="^(active|completed)$"), category: str = "all", current_user: User | None = Depends(get_current_user), db: Session = Depends(get_db)):
    expected = "completed" if tab == "completed" else "active"
    query = db.query(Mission).filter(Mission.status == expected, Mission.is_active.is_(True))
    if category not in {"all", "more"}: query = query.filter(Mission.category == category)
    rows = query.order_by(Mission.is_featured.desc(), Mission.created_at.desc()).limit(24).all()
    joined = _progress(db, current_user.id if current_user else None, [item.id for item in rows])
    items = [serialize_mission(item, joined.get(item.id)) for item in rows]
    return {"featured": [item for item in items if item["is_featured"]][:8], "latest": items[:12]}


@router.get("/{mission_id}")
def get_mission(mission_id: str, current_user: User | None = Depends(get_current_user), db: Session = Depends(get_db)):
    mission = db.query(Mission).filter((Mission.id == mission_id) | (Mission.slug == mission_id)).first()
    if not mission: raise HTTPException(status_code=404, detail="自然任务不存在")
    joined = _progress(db, current_user.id if current_user else None, [mission.id])
    return serialize_mission(mission, joined.get(mission.id))


@router.post("/{mission_id}/join")
def join_mission(mission_id: str, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    mission = db.query(Mission).filter(Mission.id == mission_id, Mission.is_active.is_(True), Mission.status == "active").with_for_update().first()
    if not mission: raise HTTPException(status_code=404, detail="任务不存在或当前不可参与")
    existing = db.query(UserMission).filter(UserMission.user_id == current_user.id, UserMission.mission_id == mission_id).first()
    if existing:
        if existing.status == "withdrawn":
            existing.status = "joined"; existing.joined_at = datetime.utcnow(); mission.participants_count += 1; db.commit()
        return {"message": "已参与该任务", "user_mission_id": existing.id, "status": existing.status}
    record = UserMission(id=str(uuid.uuid4()), user_id=current_user.id, mission_id=mission_id, progress=0, completed=False, status="joined")
    db.add(record); mission.participants_count += 1; db.commit(); db.refresh(record)
    return {"message": "成功加入任务", "user_mission_id": record.id, "status": record.status}


@router.post("/{mission_id}/progress")
def update_progress(mission_id: str, data: MissionProgress, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    record = db.query(UserMission).filter(UserMission.user_id == current_user.id, UserMission.mission_id == mission_id).with_for_update().first()
    if not record or record.status == "withdrawn": raise HTTPException(status_code=404, detail="尚未参与该任务")
    mission = db.get(Mission, mission_id)
    if not mission: raise HTTPException(status_code=404, detail="自然任务不存在")
    was_completed = record.completed
    record.progress = max(0, min(data.progress, mission.target_count))
    if not was_completed and record.progress >= mission.target_count:
        record.completed = True; record.status = "completed"; record.completed_at = datetime.utcnow(); current_user.xp += mission.xp_reward
    db.commit(); db.refresh(record)
    return {"progress": record.progress, "completed": record.completed, "completed_at": record.completed_at.isoformat() if record.completed_at else None}
