import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Text
)
from sqlalchemy.orm import relationship
from app.database import Base


class Observation(Base):
    __tablename__ = "observations"
    __table_args__ = {"comment": "观测记录表 — 用户提交的物种观测数据，包含地理位置、AI识别结果与环境信息"}

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), comment="观测记录唯一标识 (UUID)")
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, comment="观测者用户 ID")
    species_id = Column(String(36), ForeignKey("species.id"), nullable=True, comment="识别到的物种 ID (AI 未确认时为 NULL)")
    image_url = Column(String(500), nullable=True, comment="观测照片 URL")
    latitude = Column(Float, nullable=False, comment="观测地点纬度")
    longitude = Column(Float, nullable=False, comment="观测地点经度")
    address = Column(String(500), nullable=True, comment="观测地点文字描述/地址")
    notes = Column(Text, nullable=True, comment="用户备注/观察笔记")
    confidence_score = Column(Float, nullable=True, comment="AI 识别置信度 (0.0-1.0)")
    ai_identified = Column(Boolean, default=False, comment="是否经过 AI 自动识别")
    identified_species_name = Column(String(255), nullable=True, comment="AI 识别的物种名称 (未入库时的临时名称)")
    weather = Column(String(100), nullable=True, comment="观测时天气状况")
    temperature = Column(Float, nullable=True, comment="观测时温度 (°C)")
    likes_count = Column(Integer, default=0, comment="该记录的点赞总数")
    comments_count = Column(Integer, default=0, comment="该记录的评论总数")
    created_at = Column(DateTime, default=datetime.utcnow, comment="观测提交时间")

    user = relationship("User", back_populates="observations")
    species = relationship("Species", back_populates="observations")
    posts = relationship("Post", back_populates="observation")
