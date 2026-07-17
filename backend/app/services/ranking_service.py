from typing import List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.models.user import User
from app.models.observation import Observation


def get_global_leaderboard(db: Session, limit: int = 50) -> List[dict]:
    users = (
        db.query(User)
        .filter(User.is_active == True)
        .order_by(User.xp.desc())
        .limit(limit)
        .all()
    )
    result = []
    for rank, user in enumerate(users, 1):
        result.append({
            "rank": rank,
            "user_id": user.id,
            "username": user.username,
            "display_name": user.display_name,
            "avatar_url": user.avatar_url,
            "level": user.level,
            "xp": user.xp,
            "total_observations": user.total_observations,
        })
    return result


def get_regional_leaderboard(
    db: Session, lat: float, lng: float, radius_km: float = 500, limit: int = 50
) -> List[dict]:
    lat_range = radius_km / 111.0
    lng_range = radius_km / (111.0 * max(abs(lat * 0.01745), 0.01))
    users = (
        db.query(User)
        .filter(
            User.is_active == True,
            User.latitude.isnot(None),
            User.longitude.isnot(None),
            User.latitude.between(lat - lat_range, lat + lat_range),
            User.longitude.between(lng - lng_range, lng + lng_range),
        )
        .order_by(User.xp.desc())
        .limit(limit)
        .all()
    )
    result = []
    for rank, user in enumerate(users, 1):
        result.append({
            "rank": rank,
            "user_id": user.id,
            "username": user.username,
            "display_name": user.display_name,
            "avatar_url": user.avatar_url,
            "level": user.level,
            "xp": user.xp,
            "total_observations": user.total_observations,
        })
    return result


def calculate_level(xp: int) -> int:
    return max(1, int((xp / 100) ** 0.5) + 1)
