import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text
)
from sqlalchemy.orm import relationship
from app.database import Base


class User(Base):
    __tablename__ = "users"
    __table_args__ = {"comment": "用户表 — 存储注册用户的基本信息、认证凭证、经验值与地理位置"}

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), comment="用户唯一标识 (UUID)")
    email = Column(String(191), unique=True, nullable=False, index=True, comment="邮箱地址，用于登录和通知")
    username = Column(String(50), unique=True, nullable=False, index=True, comment="用户名，全局唯一")
    display_name = Column(String(100), nullable=True, comment="用户昵称/显示名称")
    avatar_url = Column(String(500), nullable=True, comment="头像图片 URL")
    cover_url = Column(String(500), nullable=True, comment="观察者主页封面图片 URL")
    location_name = Column(String(200), nullable=True, comment="用户公开展示地区")
    membership_title = Column(String(100), nullable=True, comment="社区身份或会员称号")
    is_verified_observer = Column(Boolean, nullable=False, default=False, comment="是否为平台认证自然观察者")
    bio = Column(Text, nullable=True, comment="用户个人简介")
    password_hash = Column(String(255), nullable=True, comment="密码哈希值 (bcrypt)")
    auth_provider = Column(String(20), nullable=False, default="email", comment="认证来源: email / google / wechat")
    auth_provider_id = Column(String(255), nullable=True, comment="第三方认证平台用户 ID")
    level = Column(Integer, default=1, comment="用户等级，根据经验值自动升级")
    xp = Column(Integer, default=0, comment="累计经验值")
    total_observations = Column(Integer, default=0, comment="用户提交的观测记录总数")
    latitude = Column(Float, nullable=True, comment="用户当前位置纬度")
    longitude = Column(Float, nullable=True, comment="用户当前位置经度")
    is_active = Column(Boolean, default=True, comment="账户是否激活")
    is_admin = Column(Boolean, default=False, comment="是否为管理员")
    created_at = Column(DateTime, default=datetime.utcnow, comment="注册时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="最后更新时间")

    observations = relationship("Observation", back_populates="user")
    achievements = relationship("UserAchievement", back_populates="user")
    missions = relationship("UserMission", back_populates="user")
    posts = relationship("Post", back_populates="user")
    comments = relationship("Comment", back_populates="user")


class UserAchievement(Base):
    __tablename__ = "user_achievements"
    __table_args__ = {"comment": "用户成就关联表 — 记录用户已获得的成就及进度"}

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), comment="记录唯一标识 (UUID)")
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, comment="关联用户 ID")
    achievement_id = Column(String(36), ForeignKey("achievements.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, comment="关联成就 ID")
    progress = Column(Integer, default=0, comment="当前完成进度 (0-100)")
    earned_at = Column(DateTime, nullable=True, comment="成就获得时间，未完成时为 NULL")

    user = relationship("User", back_populates="achievements")
    achievement = relationship("Achievement", back_populates="user_achievements")
