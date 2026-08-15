import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text, Boolean, Index, UniqueConstraint
from sqlalchemy.orm import relationship
from app.database import Base


class Mission(Base):
    __tablename__ = "missions"
    __table_args__ = (Index("ix_missions_status_category", "status", "category"), {"comment": "自然任务与保护行动主表"})

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), comment="任务唯一标识 (UUID)")
    title = Column(String(200), nullable=False, comment="任务标题")
    slug = Column(String(220), nullable=True, unique=True, index=True, comment="任务路由唯一标识")
    summary = Column(String(500), nullable=True, comment="任务卡片摘要")
    description = Column(Text, nullable=True, comment="任务详细描述")
    image_url = Column(String(500), nullable=True, comment="任务封面图 URL")
    mission_type = Column(String(20), nullable=False, comment="任务类型: daily / weekly / special / region")
    category = Column(String(40), nullable=False, default="other", comment="任务分类 bird/plant/insect/aquatic/wildlife/restoration/other")
    scope_type = Column(String(20), nullable=False, default="national", comment="任务地域范围 national/regional/local")
    region_label = Column(String(200), nullable=True, comment="任务地域展示文本")
    status = Column(String(20), nullable=False, default="active", comment="任务状态 draft/upcoming/active/completed/archived")
    is_featured = Column(Boolean, nullable=False, default=False, comment="是否精选任务")
    is_long_term = Column(Boolean, nullable=False, default=False, comment="是否长期任务")
    participants_count = Column(Integer, nullable=False, default=0, comment="参与人数缓存")
    records_count = Column(Integer, nullable=False, default=0, comment="已提交观察记录数缓存")
    covered_regions_count = Column(Integer, nullable=False, default=0, comment="已覆盖地区数缓存")
    progress_percent = Column(Integer, nullable=False, default=0, comment="任务总体进度百分比 0-100")
    organizer_name = Column(String(200), nullable=True, comment="组织方名称")
    target_count = Column(Integer, default=10, comment="完成任务需要的目标数量 (如观测次数)")
    xp_reward = Column(Integer, default=100, comment="完成任务奖励的经验值")
    start_date = Column(DateTime, nullable=True, comment="任务开始时间")
    end_date = Column(DateTime, nullable=True, comment="任务截止时间")
    is_active = Column(Boolean, default=True, comment="任务是否当前有效")
    created_at = Column(DateTime, default=datetime.utcnow, comment="任务创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False, comment="更新时间")

    user_missions = relationship("UserMission", back_populates="mission")


class UserMission(Base):
    __tablename__ = "user_missions"
    __table_args__ = (UniqueConstraint("user_id", "mission_id", name="uq_user_missions_user_mission"), {"comment": "用户任务进度表"})

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), comment="记录唯一标识 (UUID)")
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, comment="参与用户 ID")
    mission_id = Column(String(36), ForeignKey("missions.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, comment="关联任务 ID")
    progress = Column(Integer, default=0, comment="当前完成进度 (0-target_count)")
    completed = Column(Boolean, default=False, comment="是否已完成")
    completed_at = Column(DateTime, nullable=True, comment="完成时间，未完成时为 NULL")
    status = Column(String(20), nullable=False, default="joined", comment="参与状态 joined/completed/withdrawn")
    joined_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="加入时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False, comment="更新时间")

    user = relationship("User", back_populates="missions")
    mission = relationship("Mission", back_populates="user_missions")
