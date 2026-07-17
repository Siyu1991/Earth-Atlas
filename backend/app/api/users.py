from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from app.database import get_db
from app.api.deps import require_user, get_current_user
from app.models.user import User, UserAchievement
from app.models.mission import UserMission
from app.models.observation import Observation
from app.schemas.user import UserResponse, UserUpdate, UserPublic
from app.services import ranking_service

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/leaderboard")
def get_leaderboard(db: Session = Depends(get_db)):
    return ranking_service.get_global_leaderboard(db)


@router.get("/leaderboard/regional")
def get_regional_leaderboard(
    lat: float = 0.0, lng: float = 0.0, radius_km: float = 500,
    db: Session = Depends(get_db),
):
    return ranking_service.get_regional_leaderboard(db, lat, lng, radius_km)


@router.get("/me", response_model=UserResponse)
def get_my_profile(current_user: User = Depends(require_user)):
    return current_user


@router.put("/me", response_model=UserResponse)
def update_my_profile(data: UserUpdate, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(current_user, field, value)
    db.commit()
    db.refresh(current_user)
    return current_user


@router.get("/me/observations")
def get_my_observations(
    page: int = 1, page_size: int = 20,
    current_user: User = Depends(require_user), db: Session = Depends(get_db),
):
    query = db.query(Observation).filter(Observation.user_id == current_user.id)
    total = query.count()
    items = query.order_by(Observation.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    return {
        "items": [
            {
                "id": o.id, "species_id": o.species_id, "image_url": o.image_url,
                "latitude": o.latitude, "longitude": o.longitude, "address": o.address,
                "notes": o.notes, "confidence_score": o.confidence_score,
                "likes_count": o.likes_count, "comments_count": o.comments_count,
                "created_at": o.created_at.isoformat() if o.created_at else None,
            }
            for o in items
        ],
        "total": total, "page": page, "page_size": page_size,
    }


@router.get("/me/achievements")
def get_my_achievements(current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    achievements = (
        db.query(UserAchievement)
        .filter(UserAchievement.user_id == current_user.id)
        .all()
    )
    return [
        {
            "id": ua.id, "achievement_id": ua.achievement_id,
            "progress": ua.progress,
            "earned_at": ua.earned_at.isoformat() if ua.earned_at else None,
            "name": ua.achievement.name if ua.achievement else None,
            "description": ua.achievement.description if ua.achievement else None,
            "category": ua.achievement.category if ua.achievement else None,
            "xp_reward": ua.achievement.xp_reward if ua.achievement else 0,
        }
        for ua in achievements
    ]


@router.get("/me/missions")
def get_my_missions(current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    missions = (
        db.query(UserMission)
        .filter(UserMission.user_id == current_user.id)
        .all()
    )
    return [
        {
            "id": um.id, "mission_id": um.mission_id,
            "progress": um.progress, "completed": um.completed,
            "completed_at": um.completed_at.isoformat() if um.completed_at else None,
            "title": um.mission.title if um.mission else None,
            "description": um.mission.description if um.mission else None,
            "mission_type": um.mission.mission_type if um.mission else None,
            "target_count": um.mission.target_count if um.mission else 0,
            "xp_reward": um.mission.xp_reward if um.mission else 0,
        }
        for um in missions
    ]


@router.get("/{user_id}")
def get_user_profile(user_id: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id, User.is_active == True).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    return {
        "id": user.id, "username": user.username,
        "display_name": user.display_name, "avatar_url": user.avatar_url,
        "bio": user.bio, "level": user.level, "xp": user.xp,
        "total_observations": user.total_observations,
        "created_at": user.created_at.isoformat() if user.created_at else None,
    }


@router.get("/{user_id}/achievements")
def get_user_achievements(user_id: str, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="User not found")
    achievements = (
        db.query(UserAchievement)
        .filter(UserAchievement.user_id == user_id)
        .all()
    )
    return [
        {
            "id": ua.id, "achievement_id": ua.achievement_id,
            "progress": ua.progress,
            "earned_at": ua.earned_at.isoformat() if ua.earned_at else None,
            "name": ua.achievement.name if ua.achievement else None,
            "category": ua.achievement.category if ua.achievement else None,
        }
        for ua in achievements
    ]
