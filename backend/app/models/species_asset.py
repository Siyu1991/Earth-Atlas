import uuid
from datetime import datetime

from sqlalchemy import (
    BigInteger, Boolean, Column, DateTime, ForeignKey, Index, Integer,
    Numeric, String, Text,
)
from sqlalchemy.orm import relationship

from app.database import Base


class SpeciesAsset(Base):
    __tablename__ = "species_assets"
    __table_args__ = (
        Index("ix_species_assets_filter", "species_id", "asset_type", "view_type", "life_stage", "review_status"),
        Index("ix_species_assets_primary", "species_id", "is_primary", "review_status"),
        {"comment": "物种资源表 — 保存物种的多场景图片、生成元数据与科学审核结果；species_id 由业务层维护逻辑关联", "mysql_engine": "InnoDB", "mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_unicode_ci"},
    )

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), comment="物种资源唯一标识 (UUID)")
    species_id = Column(String(36), ForeignKey("species.id", ondelete="CASCADE", onupdate="CASCADE", name="fk_species_assets_species_id"), nullable=False, index=True, comment="关联物种 ID")
    asset_type = Column(String(20), nullable=False, comment="资源场景类型: specimen/habitat/behavior/anatomy/lifecycle/editorial")
    view_type = Column(String(20), nullable=True, comment="主体观察角度: full_body/three_quarter/lateral/dorsal/ventral/front/detail")
    sex = Column(String(15), nullable=True, comment="性别: male/female/hermaphrodite/unknown")
    life_stage = Column(String(20), nullable=True, comment="生命周期阶段: egg/larva/nymph/pupa/juvenile/subadult/adult/senescent/unknown")
    background = Column(String(20), nullable=True, comment="背景类型: transparent/environment/studio/plain")
    source_type = Column(String(20), nullable=False, default="generated", comment="资源来源: generated/photograph/illustration/museum/external/user_upload")
    prompt_version = Column(String(50), nullable=True, comment="图片生成提示词版本")
    prompt_text = Column(Text, nullable=True, comment="图片生成时使用的完整提示词快照")
    model = Column(String(100), nullable=True, comment="图片生成模型名称及版本")
    generation_seed = Column(BigInteger, nullable=True, comment="图片生成随机种子")
    width = Column(Integer, nullable=False, comment="原始资源宽度 (像素)")
    height = Column(Integer, nullable=False, comment="原始资源高度 (像素)")
    mime_type = Column(String(50), nullable=True, comment="资源 MIME 类型")
    file_size = Column(BigInteger, nullable=True, comment="资源文件大小 (字节)")
    review_status = Column(String(20), nullable=False, default="pending", index=True, comment="审核状态: pending/in_review/approved/needs_revision/rejected")
    scientific_accuracy_score = Column(Numeric(5, 2), nullable=True, comment="科学准确性评分 (0-100)")
    style_consistency_score = Column(Numeric(5, 2), nullable=True, comment="视觉风格一致性评分 (0-100)")
    review_note = Column(Text, nullable=True, comment="科学审核意见或退回原因")
    storage_url = Column(String(1000), nullable=False, comment="原始资源存储地址")
    thumbnail_url = Column(String(1000), nullable=True, comment="缩略图存储地址")
    is_primary = Column(Boolean, nullable=False, default=False, comment="是否为物种默认主图；每个物种最多一张")
    sort_order = Column(Integer, nullable=False, default=0, comment="同一物种资源的展示顺序")
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow, comment="资源创建时间")
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow, comment="资源最后更新时间")

    species = relationship("Species", back_populates="assets")
