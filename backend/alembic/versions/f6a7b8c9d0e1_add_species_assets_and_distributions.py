"""新增物种资源、物种分布及观测海拔字段

Revision ID: f6a7b8c9d0e1
Revises: e5f6a7b8c9d0
Create Date: 2026-08-11 00:00:00
"""
from alembic import op
import sqlalchemy as sa


revision = "f6a7b8c9d0e1"
down_revision = "e5f6a7b8c9d0"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "species_assets",
        sa.Column("id", sa.String(36), primary_key=True, comment="物种资源唯一标识 (UUID)"),
        sa.Column("species_id", sa.String(36), nullable=False, comment="关联物种 ID"),
        sa.Column("asset_type", sa.String(20), nullable=False, comment="资源场景类型: specimen/habitat/behavior/anatomy/lifecycle/editorial"),
        sa.Column("view_type", sa.String(20), nullable=True, comment="主体观察角度: full_body/three_quarter/lateral/dorsal/ventral/front/detail"),
        sa.Column("sex", sa.String(15), nullable=True, comment="性别: male/female/hermaphrodite/unknown"),
        sa.Column("life_stage", sa.String(20), nullable=True, comment="生命周期阶段: egg/larva/nymph/pupa/juvenile/subadult/adult/senescent/unknown"),
        sa.Column("background", sa.String(20), nullable=True, comment="背景类型: transparent/environment/studio/plain"),
        sa.Column("source_type", sa.String(20), nullable=False, server_default="generated", comment="资源来源: generated/photograph/illustration/museum/external/user_upload"),
        sa.Column("prompt_version", sa.String(50), nullable=True, comment="图片生成提示词版本"),
        sa.Column("prompt_text", sa.Text, nullable=True, comment="图片生成时使用的完整提示词快照"),
        sa.Column("model", sa.String(100), nullable=True, comment="图片生成模型名称及版本"),
        sa.Column("generation_seed", sa.BigInteger, nullable=True, comment="图片生成随机种子"),
        sa.Column("width", sa.Integer, nullable=False, comment="原始资源宽度 (像素)"),
        sa.Column("height", sa.Integer, nullable=False, comment="原始资源高度 (像素)"),
        sa.Column("mime_type", sa.String(50), nullable=True, comment="资源 MIME 类型"),
        sa.Column("file_size", sa.BigInteger, nullable=True, comment="资源文件大小 (字节)"),
        sa.Column("review_status", sa.String(20), nullable=False, server_default="pending", comment="审核状态: pending/in_review/approved/needs_revision/rejected"),
        sa.Column("scientific_accuracy_score", sa.Numeric(5, 2), nullable=True, comment="科学准确性评分 (0-100)"),
        sa.Column("style_consistency_score", sa.Numeric(5, 2), nullable=True, comment="视觉风格一致性评分 (0-100)"),
        sa.Column("review_note", sa.Text, nullable=True, comment="科学审核意见或退回原因"),
        sa.Column("storage_url", sa.String(1000), nullable=False, comment="原始资源存储地址"),
        sa.Column("thumbnail_url", sa.String(1000), nullable=True, comment="缩略图存储地址"),
        sa.Column("is_primary", sa.Boolean, nullable=False, server_default=sa.false(), comment="是否为物种默认主图；每个物种最多一张"),
        sa.Column("sort_order", sa.Integer, nullable=False, server_default="0", comment="同一物种资源的展示顺序"),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now(), comment="资源创建时间"),
        sa.Column("updated_at", sa.DateTime, nullable=False, server_default=sa.func.now(), comment="资源最后更新时间"),
        sa.CheckConstraint("width > 0", name="ck_species_assets_width_positive"),
        sa.CheckConstraint("height > 0", name="ck_species_assets_height_positive"),
        sa.CheckConstraint("file_size IS NULL OR file_size >= 0", name="ck_species_assets_file_size_nonnegative"),
        sa.CheckConstraint("scientific_accuracy_score IS NULL OR scientific_accuracy_score BETWEEN 0 AND 100", name="ck_species_assets_scientific_score"),
        sa.CheckConstraint("style_consistency_score IS NULL OR style_consistency_score BETWEEN 0 AND 100", name="ck_species_assets_style_score"),
        comment="物种资源表 — 保存物种的多场景图片、生成元数据与科学审核结果；species_id 由业务层维护逻辑关联",
        mysql_engine="InnoDB",
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_unicode_ci",
    )
    op.create_index("ix_species_assets_species_id", "species_assets", ["species_id"])
    op.create_index("ix_species_assets_review_status", "species_assets", ["review_status"])
    op.create_index("ix_species_assets_filter", "species_assets", ["species_id", "asset_type", "view_type", "life_stage", "review_status"])
    op.create_index("ix_species_assets_primary", "species_assets", ["species_id", "is_primary", "review_status"])

    op.create_table(
        "species_distributions",
        sa.Column("id", sa.String(36), primary_key=True, comment="物种分布记录唯一标识 (UUID)"),
        sa.Column("species_id", sa.String(36), nullable=False, comment="关联物种 ID"),
        sa.Column("region_name", sa.String(255), nullable=False, comment="分布地区显示名称"),
        sa.Column("country_code", sa.String(2), nullable=True, comment="ISO 3166-1 两位国家或地区代码"),
        sa.Column("admin_level_1", sa.String(100), nullable=True, comment="一级行政区名称，如省、州或自治区"),
        sa.Column("admin_level_2", sa.String(100), nullable=True, comment="二级行政区名称，如市、县"),
        sa.Column("locality", sa.String(255), nullable=True, comment="具体地点、保护区或生态区域名称"),
        sa.Column("latitude", sa.Numeric(9, 6), nullable=False, comment="分布中心纬度，WGS84，范围 -90 至 90"),
        sa.Column("longitude", sa.Numeric(9, 6), nullable=False, comment="分布中心经度，WGS84，范围 -180 至 180"),
        sa.Column("radius_km", sa.Numeric(10, 2), nullable=False, server_default="0", comment="该分布中心代表的覆盖半径 (千米)"),
        sa.Column("accuracy_meters", sa.Integer, nullable=True, comment="分布坐标水平精度 (米)"),
        sa.Column("elevation_min_m", sa.Numeric(8, 2), nullable=True, comment="适生海拔下限 (米)"),
        sa.Column("elevation_max_m", sa.Numeric(8, 2), nullable=True, comment="适生海拔上限 (米)"),
        sa.Column("elevation_datum", sa.String(20), nullable=True, comment="海拔基准: msl/wgs84_ellipsoid/unknown"),
        sa.Column("occurrence_status", sa.String(20), nullable=False, server_default="native", comment="出现性质: native/introduced/endemic/vagrant/migratory/uncertain/locally_extinct"),
        sa.Column("seasonality", sa.String(20), nullable=False, server_default="unknown", comment="季节性: resident/breeding/non_breeding/passage/seasonal/unknown"),
        sa.Column("abundance_level", sa.String(20), nullable=True, comment="丰富度: rare/low/medium/high/abundant/unknown"),
        sa.Column("habitat_type", sa.String(50), nullable=True, comment="该分布位置对应的生态系统类型"),
        sa.Column("valid_from_month", sa.Integer, nullable=True, comment="季节有效起始月份 (1-12)"),
        sa.Column("valid_to_month", sa.Integer, nullable=True, comment="季节有效结束月份 (1-12)"),
        sa.Column("source_name", sa.String(255), nullable=True, comment="分布数据来源名称"),
        sa.Column("source_url", sa.String(1000), nullable=True, comment="分布数据来源链接"),
        sa.Column("source_record_id", sa.String(255), nullable=True, comment="外部数据源中的记录 ID"),
        sa.Column("verification_status", sa.String(20), nullable=False, server_default="unverified", comment="验证状态: unverified/verified/expert_verified/rejected"),
        sa.Column("verification_note", sa.Text, nullable=True, comment="分布记录审核意见"),
        sa.Column("last_observed_at", sa.DateTime, nullable=True, comment="该地区最近一次确认观测时间"),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now(), comment="分布记录创建时间"),
        sa.Column("updated_at", sa.DateTime, nullable=False, server_default=sa.func.now(), comment="分布记录最后更新时间"),
        sa.CheckConstraint("latitude BETWEEN -90 AND 90", name="ck_species_distributions_latitude"),
        sa.CheckConstraint("longitude BETWEEN -180 AND 180", name="ck_species_distributions_longitude"),
        sa.CheckConstraint("radius_km >= 0", name="ck_species_distributions_radius"),
        sa.CheckConstraint("accuracy_meters IS NULL OR accuracy_meters >= 0", name="ck_species_distributions_accuracy"),
        sa.CheckConstraint("valid_from_month IS NULL OR valid_from_month BETWEEN 1 AND 12", name="ck_species_distributions_from_month"),
        sa.CheckConstraint("valid_to_month IS NULL OR valid_to_month BETWEEN 1 AND 12", name="ck_species_distributions_to_month"),
        sa.CheckConstraint("elevation_min_m IS NULL OR elevation_max_m IS NULL OR elevation_min_m <= elevation_max_m", name="ck_species_distributions_elevation_range"),
        sa.UniqueConstraint("source_name", "source_record_id", "species_id", name="uq_species_distributions_source_record"),
        comment="物种分布表 — 保存物种在多个地区的已知分布、GPS、海拔范围与来源证据；species_id 由业务层维护逻辑关联",
        mysql_engine="InnoDB",
        mysql_charset="utf8mb4",
        mysql_collate="utf8mb4_unicode_ci",
    )
    op.create_index("ix_species_distributions_species", "species_distributions", ["species_id", "verification_status"])
    op.create_index("ix_species_distributions_gps", "species_distributions", ["latitude", "longitude"])
    op.create_index("ix_species_distributions_region", "species_distributions", ["country_code", "admin_level_1", "admin_level_2"])
    op.create_index("ix_species_distributions_nearby", "species_distributions", ["verification_status", "latitude", "longitude"])
    op.create_index("ix_species_distributions_source", "species_distributions", ["source_name", "source_record_id"])

    with op.batch_alter_table("observations") as batch_op:
        batch_op.add_column(sa.Column("altitude_m", sa.Numeric(8, 2), nullable=True, comment="拍摄位置海拔高度 (米)"))
        batch_op.add_column(sa.Column("altitude_datum", sa.String(20), nullable=True, comment="海拔基准: msl/wgs84_ellipsoid/unknown"))
        batch_op.add_column(sa.Column("vertical_accuracy_m", sa.Numeric(8, 2), nullable=True, comment="垂直定位精度 (米)，NULL 表示未知"))
        batch_op.add_column(sa.Column("horizontal_accuracy_m", sa.Numeric(8, 2), nullable=True, comment="水平定位精度 (米)，NULL 表示未知"))
        batch_op.add_column(sa.Column("location_source", sa.String(30), nullable=True, comment="位置来源: device_gps/photo_exif/camera_gps/manual/estimated/imported"))
        batch_op.add_column(sa.Column("location_captured_at", sa.DateTime, nullable=True, comment="设备或照片实际记录定位的时间"))
        batch_op.create_check_constraint("ck_observations_vertical_accuracy", "vertical_accuracy_m IS NULL OR vertical_accuracy_m >= 0")
        batch_op.create_check_constraint("ck_observations_horizontal_accuracy", "horizontal_accuracy_m IS NULL OR horizontal_accuracy_m >= 0")


def downgrade() -> None:
    with op.batch_alter_table("observations") as batch_op:
        batch_op.drop_constraint("ck_observations_horizontal_accuracy", type_="check")
        batch_op.drop_constraint("ck_observations_vertical_accuracy", type_="check")
        batch_op.drop_column("location_captured_at")
        batch_op.drop_column("location_source")
        batch_op.drop_column("horizontal_accuracy_m")
        batch_op.drop_column("vertical_accuracy_m")
        batch_op.drop_column("altitude_datum")
        batch_op.drop_column("altitude_m")
    op.drop_table("species_distributions")
    op.drop_table("species_assets")
