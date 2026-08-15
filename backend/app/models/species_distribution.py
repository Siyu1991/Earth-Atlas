import uuid
from datetime import datetime

from sqlalchemy import Column, DateTime, ForeignKey, Index, Integer, Numeric, String, Text
from sqlalchemy.orm import relationship

from app.database import Base


class SpeciesDistribution(Base):
    __tablename__ = "species_distributions"
    __table_args__ = (
        Index("ix_species_distributions_species", "species_id", "verification_status"),
        Index("ix_species_distributions_gps", "latitude", "longitude"),
        Index("ix_species_distributions_region", "country_code", "admin_level_1", "admin_level_2"),
        Index("ix_species_distributions_nearby", "verification_status", "latitude", "longitude"),
        Index("ix_species_distributions_source", "source_name", "source_record_id"),
        {"comment": "物种分布表 — 保存物种在多个地区的已知分布、GPS、海拔范围与来源证据；species_id 由业务层维护逻辑关联", "mysql_engine": "InnoDB", "mysql_charset": "utf8mb4", "mysql_collate": "utf8mb4_unicode_ci"},
    )

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), comment="物种分布记录唯一标识 (UUID)")
    species_id = Column(String(36), ForeignKey("species.id", ondelete="CASCADE", onupdate="CASCADE", name="fk_species_distributions_species_id"), nullable=False, comment="关联物种 ID")
    region_name = Column(String(255), nullable=False, comment="分布地区显示名称")
    country_code = Column(String(2), nullable=True, comment="ISO 3166-1 两位国家或地区代码")
    admin_level_1 = Column(String(100), nullable=True, comment="一级行政区名称，如省、州或自治区")
    admin_level_2 = Column(String(100), nullable=True, comment="二级行政区名称，如市、县")
    locality = Column(String(255), nullable=True, comment="具体地点、保护区或生态区域名称")
    latitude = Column(Numeric(9, 6), nullable=False, comment="分布中心纬度，WGS84，范围 -90 至 90")
    longitude = Column(Numeric(9, 6), nullable=False, comment="分布中心经度，WGS84，范围 -180 至 180")
    radius_km = Column(Numeric(10, 2), nullable=False, default=0, comment="该分布中心代表的覆盖半径 (千米)")
    accuracy_meters = Column(Integer, nullable=True, comment="分布坐标水平精度 (米)")
    elevation_min_m = Column(Numeric(8, 2), nullable=True, comment="适生海拔下限 (米)")
    elevation_max_m = Column(Numeric(8, 2), nullable=True, comment="适生海拔上限 (米)")
    elevation_datum = Column(String(20), nullable=True, comment="海拔基准: msl/wgs84_ellipsoid/unknown")
    occurrence_status = Column(String(20), nullable=False, default="native", comment="出现性质: native/introduced/endemic/vagrant/migratory/uncertain/locally_extinct")
    seasonality = Column(String(20), nullable=False, default="unknown", comment="季节性: resident/breeding/non_breeding/passage/seasonal/unknown")
    abundance_level = Column(String(20), nullable=True, comment="丰富度: rare/low/medium/high/abundant/unknown")
    habitat_type = Column(String(50), nullable=True, comment="该分布位置对应的生态系统类型")
    valid_from_month = Column(Integer, nullable=True, comment="季节有效起始月份 (1-12)")
    valid_to_month = Column(Integer, nullable=True, comment="季节有效结束月份 (1-12)")
    source_name = Column(String(255), nullable=True, comment="分布数据来源名称")
    source_url = Column(String(1000), nullable=True, comment="分布数据来源链接")
    source_record_id = Column(String(255), nullable=True, comment="外部数据源中的记录 ID")
    verification_status = Column(String(20), nullable=False, default="unverified", comment="验证状态: unverified/verified/expert_verified/rejected")
    verification_note = Column(Text, nullable=True, comment="分布记录审核意见")
    last_observed_at = Column(DateTime, nullable=True, comment="该地区最近一次确认观测时间")
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow, comment="分布记录创建时间")
    updated_at = Column(DateTime, nullable=False, default=datetime.utcnow, onupdate=datetime.utcnow, comment="分布记录最后更新时间")

    species = relationship("Species", back_populates="distributions")
