import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, DateTime, ForeignKey, Text, Boolean
)
from sqlalchemy.orm import relationship
from app.database import Base


class Mission(Base):
    __tablename__ = "missions"
    __table_args__ = {"comment": "任务/挑战表 — 平台发布的生态探索任务与成就挑战"}

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), comment="任务唯一标识 (UUID)")
    title = Column(String(200), nullable=False, comment="任务标题")
    description = Column(Text, nullable=True, comment="任务详细描述")
    image_url = Column(String(500), nullable=True, comment="任务封面图 URL")
    mission_type = Column(String(20), nullable=False, comment="任务类型: daily / weekly / special / region")
    target_count = Column(Integer, default=10, comment="完成任务需要的目标数量 (如观测次数)")
    xp_reward = Column(Integer, default=100, comment="完成任务奖励的经验值")
    start_date = Column(DateTime, nullable=True, comment="任务开始时间")
    end_date = Column(DateTime, nullable=True, comment="任务截止时间")
    is_active = Column(Boolean, default=True, comment="任务是否当前有效")
    created_at = Column(DateTime, default=datetime.utcnow, comment="任务创建时间")

    user_missions = relationship("UserMission", back_populates="mission")


class UserMission(Base):
    __tablename__ = "user_missions"
    __table_args__ = {"comment": "用户任务进度表 — 记录用户参与任务的进度与完成状态"}

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), comment="记录唯一标识 (UUID)")
    user_id = Column(String(36), ForeignKey("users.id"), nullable=False, comment="参与用户 ID")
    mission_id = Column(String(36), ForeignKey("missions.id"), nullable=False, comment="关联任务 ID")
    progress = Column(Integer, default=0, comment="当前完成进度 (0-target_count)")
    completed = Column(Boolean, default=False, comment="是否已完成")
    completed_at = Column(DateTime, nullable=True, comment="完成时间，未完成时为 NULL")

    user = relationship("User", back_populates="missions")
    mission = relationship("Mission", back_populates="user_missions")
