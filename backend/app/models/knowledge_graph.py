import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, DateTime, ForeignKey, Text, Float
)
from sqlalchemy.dialects.mysql import JSON
from sqlalchemy.orm import relationship
from app.database import Base


class KnowledgeGraphNode(Base):
    __tablename__ = "knowledge_graph_nodes"
    __table_args__ = {"comment": "知识图谱节点表 — 存储物种相关的知识节点 (物种、栖息地、特征、威胁因子等)"}

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), comment="节点唯一标识 (UUID)")
    species_id = Column(String(36), ForeignKey("species.id", ondelete="SET NULL", onupdate="CASCADE"), nullable=True, comment="关联物种 ID (物种类型节点时填写)")
    node_type = Column(String(20), nullable=False, comment="节点类型: species / habitat / trait / threat / ecosystem / region")
    label = Column(String(255), nullable=False, comment="节点显示名称")
    properties = Column(JSON, nullable=True, comment="节点扩展属性 (JSON 格式)")
    created_at = Column(DateTime, default=datetime.utcnow, comment="节点创建时间")

    species = relationship("Species", back_populates="knowledge_nodes")
    source_edges = relationship(
        "KnowledgeGraphEdge",
        foreign_keys="KnowledgeGraphEdge.source_id",
        back_populates="source",
    )
    target_edges = relationship(
        "KnowledgeGraphEdge",
        foreign_keys="KnowledgeGraphEdge.target_id",
        back_populates="target",
    )


class KnowledgeGraphEdge(Base):
    __tablename__ = "knowledge_graph_edges"
    __table_args__ = {"comment": "知识图谱边表 — 存储节点之间的关系连线 (捕食、共生、分布等)"}

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), comment="边唯一标识 (UUID)")
    source_id = Column(String(36), ForeignKey("knowledge_graph_nodes.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, comment="源节点 ID")
    target_id = Column(String(36), ForeignKey("knowledge_graph_nodes.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, comment="目标节点 ID")
    edge_type = Column(String(20), nullable=False, comment="边类型: preys_on / lives_in / has_trait / threatens / similar_to")
    weight = Column(Float, default=1.0, comment="关系强度权重 (0.0-1.0)")
    properties = Column(JSON, nullable=True, comment="边扩展属性 (JSON 格式)")
    created_at = Column(DateTime, default=datetime.utcnow, comment="边创建时间")

    source = relationship(
        "KnowledgeGraphNode",
        foreign_keys=[source_id],
        back_populates="source_edges",
    )
    target = relationship(
        "KnowledgeGraphNode",
        foreign_keys=[target_id],
        back_populates="target_edges",
    )
