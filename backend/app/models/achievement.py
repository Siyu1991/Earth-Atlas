import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, Text
from sqlalchemy.orm import relationship
from app.database import Base


class Achievement(Base):
    __tablename__ = "achievements"
    __table_args__ = {"comment": "成就定义表 — 存储平台所有可获得的成就及其解锁条件"}

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), comment="成就唯一标识 (UUID)")
    name = Column(String(100), nullable=False, comment="成就名称")
    description = Column(Text, nullable=True, comment="成就描述与解锁说明")
    icon_url = Column(String(500), nullable=True, comment="成就图标 URL")
    category = Column(String(20), nullable=False, comment="成就类别: observation / species / social / exploration / special")
    xp_reward = Column(Integer, default=0, comment="解锁奖励经验值")
    requirement_count = Column(Integer, default=1, comment="解锁所需完成次数")
    requirement_type = Column(String(50), nullable=True, comment="解锁条件类型: observe_species / post_count / visit_regions / level_up")
    created_at = Column(DateTime, default=datetime.utcnow, comment="成就定义创建时间")

    user_achievements = relationship("UserAchievement", back_populates="achievement")
