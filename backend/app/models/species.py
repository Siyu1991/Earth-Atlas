import uuid
from datetime import datetime
from sqlalchemy import Column, String, Integer, Float, Boolean, DateTime, Text, BigInteger
from sqlalchemy.dialects.mysql import JSON
from sqlalchemy.orm import relationship
from app.database import Base


class Species(Base):
    __tablename__ = "species"
    __table_args__ = {"comment": "物种信息表 — 存储物种的分类学信息、生态特征、保护状态及地理分布"}

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), comment="物种唯一标识 (UUID)")
    scientific_name = Column(String(191), unique=True, nullable=False, index=True, comment="学名 (拉丁双名法)")
    common_name = Column(String(255), nullable=False, comment="英文通用名")
    common_name_zh = Column(String(255), nullable=True, comment="中文通用名")
    kingdom = Column(String(50), nullable=False, default="Animalia", comment="界 (Kingdom): Animalia / Plantae / Fungi")
    category = Column(String(20), nullable=False, default="动物", index=True, comment="物种大类 (首页导航): 动物 / 植物 / 菌类 / 鱼类 / 昆虫")
    phylum = Column(String(50), nullable=True, comment="门 (Phylum)")
    class_name = Column(String(50), nullable=True, comment="纲 (Class)")
    order_name = Column(String(50), nullable=True, comment="目 (Order)")
    family = Column(String(50), nullable=True, comment="科 (Family)")
    genus = Column(String(50), nullable=True, comment="属 (Genus)")
    conservation_status = Column(String(5), nullable=False, default="LC", comment="IUCN 保护状态: LC / NT / VU / EN / CR / EW / EX")
    description = Column(Text, nullable=True, comment="物种描述文本")
    habitat = Column(Text, nullable=True, comment="栖息地描述")
    habitat_details = Column(JSON, nullable=True, comment="用于提示词生成的结构化栖息地信息")
    geographic_range = Column(Text, nullable=True, comment="物种地理分布范围")
    diet = Column(String(100), nullable=True, comment="食性: herbivore / carnivore / omnivore / insectivore")
    behavior = Column(Text, nullable=True, comment="行为特征描述")
    lifespan = Column(String(50), nullable=True, comment="预期寿命范围 (如 10-15 years)")
    image_urls = Column(JSON, nullable=True, comment="物种图片 URL 列表 (JSON 数组，支持多图片)")
    audio_url = Column(String(500), nullable=True, comment="物种叫声/音频 URL")
    latitude = Column(Float, nullable=True, comment="代表性分布中心纬度")
    longitude = Column(Float, nullable=True, comment="代表性分布中心经度")
    observation_count = Column(Integer, default=0, comment="该物种被观测的总次数")
    is_featured = Column(Boolean, default=False, comment="是否为精选/推荐物种")
    wikipedia_url = Column(String(500), nullable=True, comment="英文 Wikipedia 页面 URL")
    wikipedia_page_title = Column(String(255), nullable=True, comment="Wikipedia 页面标题")
    wikipedia_revision_id = Column(BigInteger, nullable=True, comment="Wikipedia 修订版本 ID")
    wikipedia_summary = Column(Text, nullable=True, comment="英文 Wikipedia 摘要")
    wikipedia_summary_zh = Column(Text, nullable=True, comment="中文 Wikipedia 摘要")
    source_updated_at = Column(DateTime, nullable=True, comment="Wikipedia 来源修订时间")
    created_at = Column(DateTime, default=datetime.utcnow, comment="记录创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment="记录最后更新时间")

    observations = relationship("Observation", back_populates="species")
    knowledge_nodes = relationship("KnowledgeGraphNode", back_populates="species")
    assets = relationship("SpeciesAsset", back_populates="species", cascade="all, delete-orphan")
    distributions = relationship("SpeciesDistribution", back_populates="species", cascade="all, delete-orphan")
