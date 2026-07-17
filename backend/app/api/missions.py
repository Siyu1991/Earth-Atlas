import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.api.deps import require_user
from app.models.user import User
from app.models.mission import Mission, UserMission
from app.schemas.mission import MissionProgress

router = APIRouter(prefix="/missions", tags=["Missions"])


@router.get("")
def list_missions(db: Session = Depends(get_db)):
    missions = db.query(Mission).filter(Mission.is_active == True).all()
    return [
        {
            "id": m.id, "title": m.title, "description": m.description,
            "image_url": m.image_url, "mission_type": m.mission_type,
            "target_count": m.target_count, "xp_reward": m.xp_reward,
            "start_date": m.start_date.isoformat() if m.start_date else None,
            "end_date": m.end_date.isoformat() if m.end_date else None,
            "is_active": m.is_active,
            "created_at": m.created_at.isoformat() if m.created_at else None,
        }
        for m in missions
    ]


@router.get("/{mission_id}")
def get_mission(mission_id: str, db: Session = Depends(get_db)):
    m = db.query(Mission).filter(Mission.id == mission_id).first()
    if not m:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mission not found")
    return {
        "id": m.id, "title": m.title, "description": m.description,
        "image_url": m.image_url, "mission_type": m.mission_type,
        "target_count": m.target_count, "xp_reward": m.xp_reward,
        "start_date": m.start_date.isoformat() if m.start_date else None,
        "end_date": m.end_date.isoformat() if m.end_date else None,
        "is_active": m.is_active,
        "created_at": m.created_at.isoformat() if m.created_at else None,
    }


@router.post("/{mission_id}/join")
def join_mission(mission_id: str, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    mission = db.query(Mission).filter(Mission.id == mission_id, Mission.is_active == True).first()
    if not mission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Mission not found or inactive")

    existing = db.query(UserMission).filter(
        UserMission.user_id == current_user.id, UserMission.mission_id == mission_id
    ).first()
    if existing:
        return {"message": "Already joined", "user_mission_id": existing.id}

    user_mission = UserMission(
        id=str(uuid.uuid4()),
        user_id=current_user.id,
        mission_id=mission_id,
        progress=0,
        completed=False,
    )
    db.add(user_mission)
    db.commit()
    db.refresh(user_mission)
    return {"message": "Joined mission", "user_mission_id": user_mission.id}


@router.post("/{mission_id}/progress")
def update_progress(
    mission_id: str, data: MissionProgress,
    current_user: User = Depends(require_user), db: Session = Depends(get_db),
):
    user_mission = db.query(UserMission).filter(
        UserMission.user_id == current_user.id, UserMission.mission_id == mission_id
    ).first()
    if not user_mission:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Not participating in this mission")

    mission = db.query(Mission).filter(Mission.id == mission_id).first()
    user_mission.progress = min(data.progress, mission.target_count if mission else data.progress)
    if user_mission.progress >= (mission.target_count if mission else 999):
        user_mission.completed = True
        user_mission.completed_at = datetime.utcnow()
        current_user.xp += mission.xp_reward if mission else 0
    db.commit()
    db.refresh(user_mission)
    return {
        "progress": user_mission.progress,
        "completed": user_mission.completed,
        "completed_at": user_mission.completed_at.isoformat() if user_mission.completed_at else None,
    }
