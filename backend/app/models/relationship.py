import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text, Float
from sqlalchemy.orm import relationship
from app.database import Base


class Relationship(Base):
    __tablename__ = "relationships"
    __table_args__ = {"comment": "物种关系表 — 记录两个物种之间的生态关系 (捕食、共生、竞争等)"}

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), comment="关系记录唯一标识 (UUID)")
    species_a_id = Column(String(36), ForeignKey("species.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, comment="物种 A 的 ID (关系发起方)")
    species_b_id = Column(String(36), ForeignKey("species.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, comment="物种 B 的 ID (关系接收方)")
    relationship_type = Column(String(20), nullable=False, comment="关系类型: predator / prey / symbiotic / competitor / parasite / mutualist")
    description = Column(Text, nullable=True, comment="关系详细描述")
    evidence_url = Column(String(500), nullable=True, comment="证据/文献链接 URL")
    created_at = Column(DateTime, default=datetime.utcnow, comment="记录创建时间")

    species_a = relationship("Species", foreign_keys=[species_a_id])
    species_b = relationship("Species", foreign_keys=[species_b_id])
