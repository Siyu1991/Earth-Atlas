import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, DateTime, ForeignKey, Text
)
from sqlalchemy.dialects.mysql import JSON
from sqlalchemy.orm import relationship
from app.database import Base


class Post(Base):
    __tablename__ = "posts"
    __table_args__ = {"comment": "社区动态表 — 用户发布的观测分享、讨论帖子"}

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), comment="帖子唯一标识 (UUID)")
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, comment="发布者用户 ID")
    observation_id = Column(String(36), ForeignKey("observations.id"), nullable=True, comment="关联的观测记录 ID (可选)")
    content = Column(Text, nullable=False, comment="帖子正文内容")
    image_urls = Column(JSON, nullable=True, comment="图片 URL 列表 (JSON 数组)")
    likes_count = Column(Integer, default=0, comment="点赞总数")
    comments_count = Column(Integer, default=0, comment="评论总数")
    created_at = Column(DateTime, default=datetime.utcnow, comment="发布时间")

    user = relationship("User", back_populates="posts")
    observation = relationship("Observation", back_populates="posts")
    comments = relationship("Comment", back_populates="post", cascade="all, delete-orphan")


class Comment(Base):
    __tablename__ = "comments"
    __table_args__ = {"comment": "评论表 — 用户对社区帖子的评论回复"}

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), comment="评论唯一标识 (UUID)")
    post_id = Column(String(36), ForeignKey("posts.id"), nullable=False, comment="所属帖子 ID")
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, comment="评论者用户 ID")
    content = Column(Text, nullable=False, comment="评论正文内容")
    created_at = Column(DateTime, default=datetime.utcnow, comment="评论时间")

    post = relationship("Post", back_populates="comments")
    user = relationship("User", back_populates="comments")
