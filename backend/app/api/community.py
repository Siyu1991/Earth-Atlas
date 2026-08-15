import uuid
from datetime import datetime

from fastapi import APIRouter, Depends, HTTPException, Query, status
from pydantic import BaseModel, Field
from sqlalchemy import or_
from sqlalchemy.orm import Session

from app.api.deps import get_current_user, require_admin, require_user
from app.database import get_db
from app.models.community import CommunityEvent, DirectMessage, EventFavorite, EventInquiry, EventRegistration, PostFavorite, PostImage, PostLike, PostSpecies, PostTopic, Topic
from app.models.post import Comment, Post
from app.models.user import User
from app.schemas.post import CommentCreate, ModerateState, PostCreate, ShareCreate, ToggleState
from app.services.community_service import CommunityService

router = APIRouter(prefix="/community", tags=["Community"])


class InquiryCreate(BaseModel):
    content: str = Field(min_length=2, max_length=300)


class MessageCreate(BaseModel):
    content: str = Field(min_length=1, max_length=1000)


def _event_payload(event: CommunityEvent, user_id: str | None = None, db: Session | None = None, detail: bool = False) -> dict:
    favorite = registration = None
    if user_id and db:
        favorite = db.query(EventFavorite.id).filter(EventFavorite.event_id == event.id, EventFavorite.user_id == user_id).first() is not None
        record = db.query(EventRegistration).filter(EventRegistration.event_id == event.id, EventRegistration.user_id == user_id).first()
        registration = record.status if record else None
    payload = {
        "id": event.id, "title": event.title, "subtitle": event.subtitle, "summary": event.summary,
        "description": event.description, "cover_url": event.cover_url, "city": event.city, "venue": event.venue,
        "latitude": float(event.latitude) if event.latitude is not None else None,
        "longitude": float(event.longitude) if event.longitude is not None else None,
        "event_type": event.event_type, "participation_mode": event.participation_mode, "tags": event.tags or [],
        "starts_at": event.starts_at.isoformat(), "ends_at": event.ends_at.isoformat(),
        "registration_deadline": event.registration_deadline.isoformat() if event.registration_deadline else None,
        "capacity": event.capacity, "registrations_count": event.registrations_count,
        "favorites_count": event.favorites_count, "status": event.status, "is_featured": event.is_featured,
        "fee_amount": float(event.fee_amount or 0), "fee_currency": event.fee_currency,
        "fee_note": event.fee_note, "audience": event.audience,
        "is_favorited": bool(favorite), "registration_status": registration,
    }
    if detail:
        payload["organization"] = ({"id": event.organization.id, "name": event.organization.name, "avatar_url": event.organization.avatar_url, "summary": event.organization.summary, "is_verified": event.organization.is_verified, "events_count": event.organization.events_count, "participants_count": event.organization.participants_count} if event.organization else None)
        payload["schedule"] = [{"id": item.id, "time_label": item.time_label, "title": item.title, "description": item.description, "icon_key": item.icon_key} for item in event.schedule_items]
        payload["highlights"] = [{"id": item.id, "title": item.title, "description": item.description, "icon_key": item.icon_key} for item in event.highlights]
        payload["contact_text"] = event.contact_text
    return payload


def _post_or_404(db: Session, post_id: str) -> Post:
    post = db.query(Post).filter(Post.id == post_id, Post.status != "removed").first()
    if not post:
        raise HTTPException(status_code=404, detail="动态不存在")
    return post


@router.get("/feed")
def feed(
    feed_type: str = Query("discover", pattern="^(discover|following|featured)$"),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=50),
    current_user: User | None = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    return CommunityService.list_feed(db, feed_type, page, page_size, current_user.id if current_user else None)


@router.get("/home")
def community_home(current_user: User | None = Depends(get_current_user), db: Session = Depends(get_db)):
    user_id = current_user.id if current_user else None
    topics = db.query(Topic).filter(Topic.is_featured.is_(True)).order_by(Topic.sort_order, Topic.posts_count.desc()).limit(8).all()
    events = db.query(CommunityEvent).filter(CommunityEvent.status == "published", CommunityEvent.ends_at > datetime.utcnow()).order_by(CommunityEvent.is_featured.desc(), CommunityEvent.starts_at).limit(4).all()
    return {
        "feed": CommunityService.list_feed(db, "discover", 1, 6, user_id),
        "topics": [{"id": item.id, "name": item.name, "slug": item.slug, "description": item.description, "cover_url": item.cover_url, "posts_count": item.posts_count} for item in topics],
        "events": [_event_payload(item, user_id, db) for item in events],
    }


@router.get("/topics")
def list_topics(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), db: Session = Depends(get_db)):
    query = db.query(Topic).order_by(Topic.is_featured.desc(), Topic.sort_order, Topic.posts_count.desc())
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {"items": [{"id": item.id, "name": item.name, "slug": item.slug, "description": item.description, "cover_url": item.cover_url, "posts_count": item.posts_count} for item in items], "total": total, "page": page, "page_size": page_size}


@router.get("/events")
def list_events(page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100), current_user: User | None = Depends(get_current_user), db: Session = Depends(get_db)):
    query = db.query(CommunityEvent).filter(CommunityEvent.status == "published").order_by(CommunityEvent.starts_at.desc())
    total = query.count()
    items = query.offset((page - 1) * page_size).limit(page_size).all()
    return {"items": [_event_payload(item, current_user.id if current_user else None, db) for item in items], "total": total}


@router.get("/events/{event_id}")
def get_event(event_id: str, current_user: User | None = Depends(get_current_user), db: Session = Depends(get_db)):
    event = db.query(CommunityEvent).filter(CommunityEvent.id == event_id).first()
    if not event: raise HTTPException(status_code=404, detail="活动不存在")
    return _event_payload(event, current_user.id if current_user else None, db, detail=True)


@router.get("/posts")
def moderation_posts(
    limit: int = Query(50, ge=1, le=100),
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    posts = db.query(Post).order_by(Post.created_at.desc()).limit(limit).all()
    return {"items": [{
        "id": item.id,
        "author": item.user.display_name or item.user.username,
        "content": item.content,
        "created_at": item.created_at.isoformat(),
        "likes": item.likes_count,
        "comment_count": item.comments_count,
        "status": "approved" if item.status == "published" else item.status,
    } for item in posts]}


@router.get("/comments")
def moderation_comments(
    limit: int = Query(50, ge=1, le=100),
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    comments = db.query(Comment).order_by(Comment.created_at.desc()).limit(limit).all()
    return {"items": [{
        "id": item.id,
        "author": item.user.display_name or item.user.username,
        "content": item.content,
        "created_at": item.created_at.isoformat(),
        "target_title": item.post.content[:36],
        "status": "approved" if item.status == "published" else item.status,
    } for item in comments]}


@router.patch("/posts/{post_id}/moderate")
def moderate_post(
    post_id: str,
    data: ModerateState,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="动态不存在")
    post.status = "published" if data.status == "approved" else data.status
    db.commit()
    return {"id": post.id, "status": data.status}


@router.patch("/comments/{comment_id}/moderate")
def moderate_comment(
    comment_id: str,
    data: ModerateState,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
):
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="评论不存在")
    comment.status = "published" if data.status == "approved" else data.status
    db.commit()
    return {"id": comment.id, "status": data.status}


@router.get("/posts/{post_id}")
def get_post(post_id: str, current_user: User | None = Depends(get_current_user), db: Session = Depends(get_db)):
    return CommunityService.serialize_post(db, _post_or_404(db, post_id), current_user.id if current_user else None, include_detail=True)


@router.post("/posts", status_code=status.HTTP_201_CREATED)
def create_post(data: PostCreate, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    if data.visibility not in {"public", "followers", "private"}:
        raise HTTPException(status_code=422, detail="无效的可见范围")
    post = Post(id=str(uuid.uuid4()), user_id=current_user.id, observation_id=data.observation_id, content=data.content.strip(), image_urls=data.image_urls, location_name=data.location_name, visibility=data.visibility, status="published", published_at=datetime.utcnow())
    db.add(post)
    db.flush()
    for index, image in enumerate(data.images):
        db.add(PostImage(id=str(uuid.uuid4()), post_id=post.id, storage_url=image.storage_url, thumbnail_url=image.thumbnail_url, width=image.width, height=image.height, sort_order=index))
    for topic_id in set(data.topic_ids):
        topic = db.query(Topic).filter(Topic.id == topic_id).first()
        if topic:
            db.add(PostTopic(id=str(uuid.uuid4()), post_id=post.id, topic_id=topic_id)); topic.posts_count += 1
    for index, species_id in enumerate(dict.fromkeys(data.species_ids)):
        db.add(PostSpecies(id=str(uuid.uuid4()), post_id=post.id, species_id=species_id, is_primary=index == 0))
    db.commit(); db.refresh(post)
    return CommunityService.serialize_post(db, post, current_user.id)


@router.delete("/posts/{post_id}", status_code=204)
def delete_post(post_id: str, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    post = db.query(Post).filter(Post.id == post_id, Post.user_id == current_user.id).first()
    if not post: raise HTTPException(status_code=404, detail="动态不存在或无权操作")
    post.status = "removed"; db.commit()


@router.put("/posts/{post_id}/like")
def like_post(post_id: str, data: ToggleState, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    return CommunityService.toggle_relation(db, PostLike, "likes_count", _post_or_404(db, post_id), current_user.id, data.active)


@router.post("/posts/{post_id}/like")
def like_post_compat(post_id: str, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    return CommunityService.toggle_relation(db, PostLike, "likes_count", _post_or_404(db, post_id), current_user.id, True)


@router.delete("/posts/{post_id}/like")
def unlike_post(post_id: str, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    return CommunityService.toggle_relation(db, PostLike, "likes_count", _post_or_404(db, post_id), current_user.id, False)


@router.put("/posts/{post_id}/favorite")
def favorite_post(post_id: str, data: ToggleState, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    return CommunityService.toggle_relation(db, PostFavorite, "favorites_count", _post_or_404(db, post_id), current_user.id, data.active)


@router.post("/posts/{post_id}/share")
def share_post(post_id: str, data: ShareCreate, db: Session = Depends(get_db)):
    post = _post_or_404(db, post_id); post.shares_count += 1; db.commit()
    return {"shares_count": post.shares_count, "share_path": f"/pages/community/post?id={post.id}", "channel": data.channel}


@router.get("/posts/{post_id}/comments")
def list_comments(post_id: str, page: int = Query(1, ge=1), page_size: int = Query(30, ge=1, le=100), db: Session = Depends(get_db)):
    query = db.query(Comment).filter(Comment.post_id == post_id, Comment.status == "published").order_by(Comment.created_at)
    total = query.count(); comments = query.offset((page - 1) * page_size).limit(page_size).all()
    return {"items": [{"id": item.id, "post_id": item.post_id, "user_id": item.user_id, "parent_id": item.parent_id, "content": item.content, "likes_count": item.likes_count, "created_at": item.created_at.isoformat(), "author": item.user.display_name or item.user.username, "avatar_url": item.user.avatar_url} for item in comments], "total": total}


@router.post("/posts/{post_id}/comments", status_code=201)
def add_comment(post_id: str, data: CommentCreate, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    post = _post_or_404(db, post_id)
    if data.parent_id and not db.query(Comment.id).filter(Comment.id == data.parent_id, Comment.post_id == post_id).first(): raise HTTPException(status_code=422, detail="父评论不存在")
    comment = Comment(id=str(uuid.uuid4()), post_id=post_id, user_id=current_user.id, parent_id=data.parent_id, content=data.content.strip())
    db.add(comment); post.comments_count += 1; db.commit(); db.refresh(comment)
    return {"id": comment.id, "content": comment.content, "parent_id": comment.parent_id, "created_at": comment.created_at.isoformat(), "author": current_user.display_name or current_user.username, "avatar_url": current_user.avatar_url}


@router.put("/users/{user_id}/follow")
def follow_user(user_id: str, data: ToggleState, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    if not db.query(User.id).filter(User.id == user_id).first(): raise HTTPException(status_code=404, detail="用户不存在")
    try: return CommunityService.toggle_follow(db, current_user.id, user_id, data.active)
    except ValueError as exc: raise HTTPException(status_code=422, detail=str(exc)) from exc


@router.get("/messages/{user_id}")
def list_direct_messages(user_id: str, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    if not db.query(User.id).filter(User.id == user_id, User.is_active.is_(True)).first():
        raise HTTPException(status_code=404, detail="用户不存在")
    rows = db.query(DirectMessage).filter(or_(
        (DirectMessage.sender_id == current_user.id) & (DirectMessage.receiver_id == user_id),
        (DirectMessage.sender_id == user_id) & (DirectMessage.receiver_id == current_user.id),
    )).order_by(DirectMessage.created_at.asc()).limit(100).all()
    unread = [row for row in rows if row.receiver_id == current_user.id and row.status == "sent"]
    for row in unread: row.status = "read"; row.read_at = datetime.utcnow()
    if unread: db.commit()
    return {"items": [{"id": row.id, "sender_id": row.sender_id, "receiver_id": row.receiver_id, "content": row.content, "status": row.status, "created_at": row.created_at.isoformat()} for row in rows]}


@router.post("/users/{user_id}/messages", status_code=201)
def send_direct_message(user_id: str, data: MessageCreate, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    if user_id == current_user.id: raise HTTPException(status_code=422, detail="不能给自己发送私信")
    if not db.query(User.id).filter(User.id == user_id, User.is_active.is_(True)).first(): raise HTTPException(status_code=404, detail="用户不存在")
    message = DirectMessage(id=str(uuid.uuid4()), sender_id=current_user.id, receiver_id=user_id, content=data.content.strip())
    db.add(message); db.commit(); db.refresh(message)
    return {"id": message.id, "sender_id": message.sender_id, "receiver_id": message.receiver_id, "content": message.content, "status": message.status, "created_at": message.created_at.isoformat()}


@router.post("/events/{event_id}/register", status_code=201)
def register_event(event_id: str, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    event = db.query(CommunityEvent).filter(CommunityEvent.id == event_id).first()
    if not event: raise HTTPException(status_code=404, detail="活动不存在")
    try: registration = CommunityService.register_event(db, event, current_user.id)
    except ValueError as exc: raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"id": registration.id, "status": registration.status, "registrations_count": event.registrations_count}


@router.delete("/events/{event_id}/register")
def cancel_event_registration(event_id: str, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    registration = db.query(EventRegistration).filter(EventRegistration.event_id == event_id, EventRegistration.user_id == current_user.id).first()
    if not registration: raise HTTPException(status_code=404, detail="尚未报名该活动")
    if registration.status in {"registered", "checked_in"}:
        event = db.get(CommunityEvent, event_id)
        if event: event.registrations_count = max(0, event.registrations_count - 1)
    registration.status = "cancelled"; registration.cancelled_at = datetime.utcnow(); db.commit()
    return {"status": "cancelled"}


@router.put("/events/{event_id}/favorite")
def favorite_event(event_id: str, data: ToggleState, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    event = db.get(CommunityEvent, event_id)
    if not event: raise HTTPException(status_code=404, detail="活动不存在")
    relation = db.query(EventFavorite).filter(EventFavorite.event_id == event_id, EventFavorite.user_id == current_user.id).first()
    if data.active and not relation:
        db.add(EventFavorite(id=str(uuid.uuid4()), event_id=event_id, user_id=current_user.id)); event.favorites_count += 1
    elif not data.active and relation:
        db.delete(relation); event.favorites_count = max(0, event.favorites_count - 1)
    db.commit(); return {"active": data.active, "count": event.favorites_count}


@router.post("/events/{event_id}/inquiries", status_code=201)
def create_event_inquiry(event_id: str, data: InquiryCreate, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    if not db.get(CommunityEvent, event_id): raise HTTPException(status_code=404, detail="活动不存在")
    inquiry = EventInquiry(id=str(uuid.uuid4()), event_id=event_id, user_id=current_user.id, content=data.content.strip())
    db.add(inquiry); db.commit(); db.refresh(inquiry)
    return {"id": inquiry.id, "status": inquiry.status, "created_at": inquiry.created_at.isoformat()}


@router.get("/leaderboard")
def leaderboard(scope: str = Query("global", pattern="^(global|regional)$"), limit: int = Query(50, ge=1, le=100), db: Session = Depends(get_db)):
    users = db.query(User).filter(User.is_active.is_(True)).order_by(User.xp.desc(), User.total_observations.desc()).limit(limit).all()
    return [{"rank": index + 1, "user_id": item.id, "display_name": item.display_name or item.username, "avatar_url": item.avatar_url, "level": item.level, "xp": item.xp, "observations_count": item.total_observations, "scope": scope} for index, item in enumerate(users)]
