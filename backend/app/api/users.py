from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import distinct, func
from sqlalchemy.orm import Session, joinedload
from app.database import get_db
from app.api.deps import require_user, get_current_user
from app.models.user import User, UserAchievement
from app.models.mission import UserMission
from app.models.observation import Observation
from app.models.species import Species
from app.models.post import Post
from app.models.community import UserFollow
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


@router.get("/{user_id}/profile")
def get_observer_profile(
    user_id: str,
    current_user: User | None = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.id == user_id, User.is_active.is_(True)).first()
    if not user:
        raise HTTPException(status_code=404, detail="自然观察者不存在")

    observations = (
        db.query(Observation)
        .options(joinedload(Observation.species))
        .filter(Observation.user_id == user_id)
        .order_by(Observation.created_at.desc())
        .limit(100)
        .all()
    )
    species_count = (
        db.query(func.count(distinct(Observation.species_id)))
        .filter(Observation.user_id == user_id, Observation.species_id.isnot(None))
        .scalar() or 0
    )
    followers = db.query(func.count(UserFollow.id)).filter(UserFollow.following_id == user_id).scalar() or 0
    following = db.query(func.count(UserFollow.id)).filter(UserFollow.follower_id == user_id).scalar() or 0
    is_following = False
    if current_user and current_user.id != user_id:
        is_following = db.query(UserFollow.id).filter(UserFollow.follower_id == current_user.id, UserFollow.following_id == user_id).first() is not None
    achievement_count = db.query(func.count(UserAchievement.id)).filter(UserAchievement.user_id == user_id, UserAchievement.earned_at.isnot(None)).scalar() or 0
    post_count = db.query(func.count(Post.id)).filter(Post.user_id == user_id, Post.status == "published").scalar() or 0

    counts = {"all": len(observations), "动物": 0, "植物": 0, "菌类": 0, "昆虫": 0}
    regions: dict[str, int] = {}
    items = []
    for observation in observations:
        species = observation.species
        category = (species.category if species else None) or "动物"
        normalized = "菌类" if category == "真菌" else category
        if normalized in counts: counts[normalized] += 1
        region = (observation.address or user.location_name or "位置未公开").split("·")[0].strip()
        regions[region] = regions.get(region, 0) + 1
        items.append({
            "id": observation.id,
            "image_url": observation.image_url,
            "species_id": observation.species_id,
            "common_name": (species.common_name_zh or species.common_name) if species else (observation.identified_species_name or "待鉴定物种"),
            "scientific_name": species.scientific_name if species else None,
            "category": normalized,
            "address": observation.address,
            "latitude": observation.latitude,
            "longitude": observation.longitude,
            "observed_at": (observation.location_captured_at or observation.created_at).isoformat() if (observation.location_captured_at or observation.created_at) else None,
            "verification_status": observation.verification_status,
            "likes_count": observation.likes_count,
            "comments_count": observation.comments_count,
            "notes": observation.notes,
        })
    highest = max(items, key=lambda item: item["likes_count"], default=None)
    return {
        "user": {"id": user.id, "username": user.username, "display_name": user.display_name or user.username, "avatar_url": user.avatar_url, "cover_url": user.cover_url, "bio": user.bio, "location_name": user.location_name, "membership_title": user.membership_title or "Earth Atlas 成员", "is_verified": user.is_verified_observer, "level": user.level, "xp": user.xp, "created_at": user.created_at.isoformat() if user.created_at else None},
        "social": {"followers": followers, "following": following, "is_following": is_following, "is_self": bool(current_user and current_user.id == user_id)},
        "stats": {"observations": len(observations), "species": species_count, "ecosystems": len(regions), "xp": user.xp, "achievements": achievement_count, "posts": post_count, "category_counts": counts},
        "summary": {"monthly_new": sum(1 for item in observations if item.created_at and item.created_at.year == datetime.utcnow().year and item.created_at.month == datetime.utcnow().month), "kingdoms": len({item.species.kingdom for item in observations if item.species and item.species.kingdom}), "highest_record": highest},
        "footprint": {"regions": [{"name": name, "count": count} for name, count in sorted(regions.items(), key=lambda pair: pair[1], reverse=True)], "favorite_region": max(regions, key=regions.get) if regions else None, "exploration_percent": min(100, len(regions) * 6)},
        "observations": items,
    }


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
