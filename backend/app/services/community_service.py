import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, joinedload, selectinload

from app.models.community import CommunityEvent, EventRegistration, PostFavorite, PostLike, PostTopic, UserFollow
from app.models.post import Post
from app.models.species import Species


class CommunityService:
    @staticmethod
    def serialize_post(db: Session, post: Post, current_user_id: Optional[str] = None, include_detail: bool = False) -> dict:
        user = post.user
        image_urls = [image.thumbnail_url or image.storage_url for image in post.images]
        if not image_urls:
            image_urls = post.image_urls or []
        species = []
        species_models = []
        for relation in post.species_tags:
            item = db.query(Species).filter(Species.id == relation.species_id).first()
            if item:
                species_models.append(item)
                species.append({"id": item.id, "name": item.common_name_zh or item.common_name, "scientific_name": item.scientific_name, "is_primary": relation.is_primary})
        liked = favorited = following = False
        if current_user_id:
            liked = db.query(PostLike.id).filter(PostLike.post_id == post.id, PostLike.user_id == current_user_id).first() is not None
            favorited = db.query(PostFavorite.id).filter(PostFavorite.post_id == post.id, PostFavorite.user_id == current_user_id).first() is not None
            following = db.query(UserFollow.id).filter(UserFollow.follower_id == current_user_id, UserFollow.following_id == post.user_id).first() is not None
        payload = {
            "id": post.id,
            "user_id": post.user_id,
            "author": user.display_name or user.username if user else "自然观察者",
            "avatar_url": user.avatar_url if user else None,
            "level": user.level if user else 1,
            "content": post.content,
            "images": image_urls,
            "location": post.location_name,
            "species": species,
            "topics": [{"id": rel.topic.id, "name": rel.topic.name, "slug": rel.topic.slug} for rel in post.topics],
            "likes_count": post.likes_count,
            "comments_count": post.comments_count,
            "favorites_count": post.favorites_count,
            "shares_count": post.shares_count,
            "is_liked": liked,
            "is_favorited": favorited,
            "is_following": following,
            "is_featured": post.is_featured,
            "created_at": post.created_at.isoformat() if post.created_at else None,
        }
        if include_detail:
            observation = post.observation
            primary_species = next((item for index, item in enumerate(species_models) if species[index]["is_primary"]), None)
            if primary_species is None and species_models:
                primary_species = species_models[0]
            status_text = {"LC": "无危", "NT": "近危", "VU": "易危", "EN": "濒危", "CR": "极危", "EW": "野外灭绝", "EX": "灭绝"}
            species_images = primary_species.image_urls if primary_species and isinstance(primary_species.image_urls, list) else []
            payload["detail"] = {
                "observer": {"records": user.total_observations if user else 0},
                "observation": {
                    "id": observation.id,
                    "address": observation.address,
                    "latitude": observation.latitude,
                    "longitude": observation.longitude,
                    "notes": observation.notes,
                    "confidence_score": observation.confidence_score,
                    "ai_identified": observation.ai_identified,
                    "identified_species_name": observation.identified_species_name,
                    "weather": observation.weather,
                    "temperature": observation.temperature,
                    "altitude_m": float(observation.altitude_m) if observation.altitude_m is not None else None,
                    "horizontal_accuracy_m": float(observation.horizontal_accuracy_m) if observation.horizontal_accuracy_m is not None else None,
                    "location_source": observation.location_source,
                    "observed_at": (observation.location_captured_at or observation.created_at).isoformat() if (observation.location_captured_at or observation.created_at) else None,
                } if observation else None,
                "species": {
                    "common_name": primary_species.common_name,
                    "conservation_status": primary_species.conservation_status,
                    "conservation_status_text": status_text.get(primary_species.conservation_status, "未评估"),
                    "traits": [value for value in (primary_species.class_name, primary_species.order_name, primary_species.family) if value],
                    "geographic_range": primary_species.geographic_range,
                    "habitat": primary_species.habitat,
                    "diet": primary_species.diet,
                    "lifespan": primary_species.lifespan,
                    "image_url": species_images[0] if species_images else None,
                } if primary_species else None,
            }
        return payload

    @classmethod
    def list_feed(cls, db: Session, feed: str, page: int, page_size: int, current_user_id: Optional[str] = None):
        query = db.query(Post).options(joinedload(Post.user), selectinload(Post.images), selectinload(Post.topics).joinedload(PostTopic.topic), selectinload(Post.species_tags)).filter(Post.status == "published", Post.visibility == "public")
        if feed == "following" and current_user_id:
            following_ids = db.query(UserFollow.following_id).filter(UserFollow.follower_id == current_user_id)
            query = query.filter(Post.user_id.in_(following_ids))
        if feed == "featured":
            query = query.filter(Post.is_featured.is_(True))
        total = query.count()
        posts = query.order_by(Post.is_featured.desc(), Post.published_at.desc(), Post.created_at.desc()).offset((page - 1) * page_size).limit(page_size).all()
        return {"items": [cls.serialize_post(db, post, current_user_id) for post in posts], "total": total, "page": page, "page_size": page_size, "has_more": page * page_size < total}

    @staticmethod
    def toggle_relation(db: Session, model, count_field: str, post: Post, user_id: str, enabled: bool):
        relation = db.query(model).filter(model.post_id == post.id, model.user_id == user_id).first()
        if enabled and relation is None:
            db.add(model(id=str(uuid.uuid4()), post_id=post.id, user_id=user_id))
            setattr(post, count_field, getattr(post, count_field) + 1)
        elif not enabled and relation is not None:
            db.delete(relation)
            setattr(post, count_field, max(0, getattr(post, count_field) - 1))
        db.commit()
        return {"active": enabled, "count": getattr(post, count_field)}

    @staticmethod
    def toggle_follow(db: Session, follower_id: str, following_id: str, enabled: bool):
        if follower_id == following_id:
            raise ValueError("不能关注自己")
        relation = db.query(UserFollow).filter(UserFollow.follower_id == follower_id, UserFollow.following_id == following_id).first()
        if enabled and relation is None:
            db.add(UserFollow(id=str(uuid.uuid4()), follower_id=follower_id, following_id=following_id))
        elif not enabled and relation is not None:
            db.delete(relation)
        db.commit()
        return {"following": enabled}

    @staticmethod
    def register_event(db: Session, event: CommunityEvent, user_id: str):
        # 锁定活动行，避免并发报名突破人数上限或重复增加缓存计数。
        event = db.query(CommunityEvent).filter(CommunityEvent.id == event.id).with_for_update().one()
        if event.status != "published" or event.ends_at <= datetime.utcnow():
            raise ValueError("活动当前不可报名")
        if event.registration_deadline and event.registration_deadline <= datetime.utcnow():
            raise ValueError("活动报名已截止")
        existing = db.query(EventRegistration).filter(EventRegistration.event_id == event.id, EventRegistration.user_id == user_id).first()
        if existing and existing.status in ("registered", "checked_in", "waitlisted"):
            return existing
        status = "waitlisted" if event.capacity is not None and event.registrations_count >= event.capacity else "registered"
        if existing:
            existing.status = status
            existing.registered_at = datetime.utcnow()
            existing.cancelled_at = None
            registration = existing
        else:
            registration = EventRegistration(id=str(uuid.uuid4()), event_id=event.id, user_id=user_id, status=status)
            db.add(registration)
        if status == "registered":
            event.registrations_count += 1
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            return db.query(EventRegistration).filter(EventRegistration.event_id == event.id, EventRegistration.user_id == user_id).one()
        db.refresh(registration)
        return registration
