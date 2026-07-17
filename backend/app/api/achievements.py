from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.models.achievement import Achievement
from app.models.user import UserAchievement

router = APIRouter(prefix="/achievements", tags=["Achievements"])


@router.get("")
def list_achievements(db: Session = Depends(get_db)):
    achievements = db.query(Achievement).all()
    return [
        {
            "id": a.id, "name": a.name, "description": a.description,
            "icon_url": a.icon_url, "category": a.category,
            "xp_reward": a.xp_reward, "requirement_count": a.requirement_count,
            "requirement_type": a.requirement_type,
            "created_at": a.created_at.isoformat() if a.created_at else None,
        }
        for a in achievements
    ]


@router.get("/{achievement_id}")
def get_achievement(achievement_id: str, db: Session = Depends(get_db)):
    a = db.query(Achievement).filter(Achievement.id == achievement_id).first()
    if not a:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Achievement not found")
    return {
        "id": a.id, "name": a.name, "description": a.description,
        "icon_url": a.icon_url, "category": a.category,
        "xp_reward": a.xp_reward, "requirement_count": a.requirement_count,
        "requirement_type": a.requirement_type,
        "created_at": a.created_at.isoformat() if a.created_at else None,
    }
