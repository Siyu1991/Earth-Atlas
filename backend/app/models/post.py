import uuid
from datetime import datetime

from sqlalchemy import Boolean, Column, DateTime, ForeignKey, Integer, String, Text
from sqlalchemy.dialects.mysql import JSON
from sqlalchemy.orm import relationship

from app.database import Base


class Post(Base):
    __tablename__ = "posts"
    __table_args__ = {"comment": "社区动态表：用户发布的自然观察、摄影和讨论内容"}

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), comment="动态唯一标识 UUID")
    user_id = Column(String(36), ForeignKey("users.id", onupdate="CASCADE"), nullable=False, index=True, comment="发布者用户 ID")
    observation_id = Column(String(36), ForeignKey("observations.id", ondelete="SET NULL", onupdate="CASCADE"), nullable=True, comment="关联观察记录 ID")
    content = Column(Text, nullable=False, comment="动态正文")
    image_urls = Column(JSON, nullable=True, comment="兼容旧数据的图片 URL 数组")
    location_name = Column(String(200), nullable=True, comment="动态展示地点")
    visibility = Column(String(20), nullable=False, default="public", comment="可见范围 public/followers/private")
    status = Column(String(20), nullable=False, default="published", comment="状态 draft/pending/published/hidden/removed")
    is_featured = Column(Boolean, nullable=False, default=False, comment="是否为社区精选")
    published_at = Column(DateTime, nullable=True, comment="正式发布时间")
    likes_count = Column(Integer, nullable=False, default=0, comment="点赞总数缓存")
    comments_count = Column(Integer, nullable=False, default=0, comment="评论总数缓存")
    favorites_count = Column(Integer, nullable=False, default=0, comment="收藏总数缓存")
    shares_count = Column(Integer, nullable=False, default=0, comment="分享总数缓存")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False, comment="更新时间")

    user = relationship("User", back_populates="posts")
    observation = relationship("Observation", back_populates="posts")
    comments = relationship("Comment", back_populates="post", cascade="all, delete-orphan")
    images = relationship("PostImage", back_populates="post", cascade="all, delete-orphan", order_by="PostImage.sort_order")
    topics = relationship("PostTopic", back_populates="post", cascade="all, delete-orphan")
    species_tags = relationship("PostSpecies", back_populates="post", cascade="all, delete-orphan")


class Comment(Base):
    __tablename__ = "comments"
    __table_args__ = {"comment": "社区评论表：支持动态评论和楼中楼回复"}

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), comment="评论唯一标识 UUID")
    post_id = Column(String(36), ForeignKey("posts.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="所属动态 ID")
    user_id = Column(String(36), ForeignKey("users.id", onupdate="CASCADE"), nullable=False, index=True, comment="评论用户 ID")
    parent_id = Column(String(36), ForeignKey("comments.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=True, comment="父评论 ID")
    content = Column(Text, nullable=False, comment="评论正文")
    likes_count = Column(Integer, nullable=False, default=0, comment="评论点赞总数缓存")
    status = Column(String(20), nullable=False, default="published", comment="状态 published/hidden/removed")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False, comment="更新时间")

    post = relationship("Post", back_populates="comments")
    user = relationship("User", back_populates="comments")
    parent = relationship("Comment", remote_side=[id], back_populates="replies")
    replies = relationship("Comment", back_populates="parent", cascade="all, delete-orphan")
