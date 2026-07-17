import uuid
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.api.deps import require_user, get_current_user
from app.models.user import User
from app.models.post import Post, Comment
from app.schemas.post import PostCreate, CommentCreate

router = APIRouter(prefix="/posts", tags=["Community"])


@router.get("")
def list_posts(page: int = 1, page_size: int = 20, db: Session = Depends(get_db)):
    query = db.query(Post).order_by(Post.created_at.desc())
    total = query.count()
    posts = query.offset((page - 1) * page_size).limit(page_size).all()
    result = []
    for p in posts:
        user = db.query(User).filter(User.id == p.user_id).first()
        result.append({
            "id": p.id, "user_id": p.user_id, "observation_id": p.observation_id,
            "content": p.content, "image_urls": p.image_urls,
            "likes_count": p.likes_count, "comments_count": p.comments_count,
            "created_at": p.created_at.isoformat() if p.created_at else None,
            "username": user.username if user else None,
            "avatar_url": user.avatar_url if user else None,
        })
    return {"items": result, "total": total, "page": page, "page_size": page_size}


@router.get("/{post_id}")
def get_post(post_id: str, db: Session = Depends(get_db)):
    p = db.query(Post).filter(Post.id == post_id).first()
    if not p:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    user = db.query(User).filter(User.id == p.user_id).first()
    return {
        "id": p.id, "user_id": p.user_id, "observation_id": p.observation_id,
        "content": p.content, "image_urls": p.image_urls,
        "likes_count": p.likes_count, "comments_count": p.comments_count,
        "created_at": p.created_at.isoformat() if p.created_at else None,
        "username": user.username if user else None,
        "avatar_url": user.avatar_url if user else None,
    }


@router.post("", status_code=status.HTTP_201_CREATED)
def create_post(data: PostCreate, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    post = Post(
        id=str(uuid.uuid4()),
        user_id=current_user.id,
        observation_id=data.observation_id,
        content=data.content,
        image_urls=data.image_urls,
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    return {
        "id": post.id, "user_id": post.user_id,
        "content": post.content, "image_urls": post.image_urls,
        "created_at": post.created_at.isoformat() if post.created_at else None,
    }


@router.delete("/{post_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(post_id: str, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    post = db.query(Post).filter(Post.id == post_id, Post.user_id == current_user.id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found or not owned by user")
    db.delete(post)
    db.commit()
    return None


@router.post("/{post_id}/like")
def toggle_like_post(post_id: str, db: Session = Depends(get_db)):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    post.likes_count += 1
    db.commit()
    return {"likes_count": post.likes_count}


@router.get("/{post_id}/comments")
def list_comments(post_id: str, db: Session = Depends(get_db)):
    comments = db.query(Comment).filter(Comment.post_id == post_id).order_by(Comment.created_at.asc()).all()
    result = []
    for c in comments:
        user = db.query(User).filter(User.id == c.user_id).first()
        result.append({
            "id": c.id, "post_id": c.post_id, "user_id": c.user_id,
            "content": c.content,
            "created_at": c.created_at.isoformat() if c.created_at else None,
            "username": user.username if user else None,
            "avatar_url": user.avatar_url if user else None,
        })
    return result


@router.post("/{post_id}/comments", status_code=status.HTTP_201_CREATED)
def add_comment(post_id: str, data: CommentCreate, current_user: User = Depends(require_user), db: Session = Depends(get_db)):
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Post not found")
    comment = Comment(
        id=str(uuid.uuid4()),
        post_id=post_id,
        user_id=current_user.id,
        content=data.content,
    )
    db.add(comment)
    post.comments_count += 1
    db.commit()
    db.refresh(comment)
    user = db.query(User).filter(User.id == current_user.id).first()
    return {
        "id": comment.id, "post_id": comment.post_id, "user_id": comment.user_id,
        "content": comment.content,
        "created_at": comment.created_at.isoformat() if comment.created_at else None,
        "username": user.username if user else None,
        "avatar_url": user.avatar_url if user else None,
    }
