import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Integer, Float, Boolean, DateTime, ForeignKey, Numeric, Text
)
from sqlalchemy.orm import relationship
from app.database import Base


class Observation(Base):
    __tablename__ = "observations"
    __table_args__ = {"comment": "观测记录表 — 用户提交的物种观测数据，包含地理位置、AI识别结果与环境信息"}

    id = Column(String(36), primary_key=True, default=lambda: str(uuid.uuid4()), comment="观测记录唯一标识 (UUID)")
    user_id = Column(String(36), ForeignKey("users.id", onupdate="CASCADE"), nullable=False, comment="观测者用户 ID")
    species_id = Column(String(36), ForeignKey("species.id", ondelete="SET NULL", onupdate="CASCADE"), nullable=True, comment="识别到的物种 ID (AI 未确认时为 NULL)")
    image_url = Column(String(500), nullable=True, comment="观测照片 URL")
    latitude = Column(Float, nullable=False, comment="观测地点纬度")
    longitude = Column(Float, nullable=False, comment="观测地点经度")
    altitude_m = Column(Numeric(8, 2), nullable=True, comment="拍摄位置海拔高度 (米)")
    altitude_datum = Column(String(20), nullable=True, comment="海拔基准: msl/wgs84_ellipsoid/unknown")
    vertical_accuracy_m = Column(Numeric(8, 2), nullable=True, comment="垂直定位精度 (米)，NULL 表示未知")
    horizontal_accuracy_m = Column(Numeric(8, 2), nullable=True, comment="水平定位精度 (米)，NULL 表示未知")
    location_source = Column(String(30), nullable=True, comment="位置来源: device_gps/photo_exif/camera_gps/manual/estimated/imported")
    location_captured_at = Column(DateTime, nullable=True, comment="设备或照片实际记录定位的时间")
    address = Column(String(500), nullable=True, comment="观测地点文字描述/地址")
    notes = Column(Text, nullable=True, comment="用户备注/观察笔记")
    confidence_score = Column(Float, nullable=True, comment="AI 识别置信度 (0.0-1.0)")
    ai_identified = Column(Boolean, default=False, comment="是否经过 AI 自动识别")
    identified_species_name = Column(String(255), nullable=True, comment="AI 识别的物种名称 (未入库时的临时名称)")
    weather = Column(String(100), nullable=True, comment="观测时天气状况")
    temperature = Column(Float, nullable=True, comment="观测时温度 (°C)")
    likes_count = Column(Integer, default=0, comment="该记录的点赞总数")
    comments_count = Column(Integer, default=0, comment="该记录的评论总数")
    verification_status = Column(String(20), nullable=False, default="pending", comment="鉴定状态 pending/confirmed/rejected")
    verified_at = Column(DateTime, nullable=True, comment="最终确认时间")
    created_at = Column(DateTime, default=datetime.utcnow, comment="观测提交时间")

    user = relationship("User", back_populates="observations")
    species = relationship("Species", back_populates="observations")
    posts = relationship("Post", back_populates="observation")
