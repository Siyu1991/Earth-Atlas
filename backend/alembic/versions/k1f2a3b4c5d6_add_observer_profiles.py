"""新增自然观察者档案字段与观察鉴定状态

Revision ID: k1f2a3b4c5d6
Revises: j0e1f2a3b4c5
"""
from alembic import op
import sqlalchemy as sa

revision = "k1f2a3b4c5d6"
down_revision = "j0e1f2a3b4c5"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("users", sa.Column("cover_url", sa.String(500), nullable=True, comment="观察者主页封面图片 URL"))
    op.add_column("users", sa.Column("location_name", sa.String(200), nullable=True, comment="用户公开展示地区"))
    op.add_column("users", sa.Column("membership_title", sa.String(100), nullable=True, comment="社区身份或会员称号"))
    op.add_column("users", sa.Column("is_verified_observer", sa.Boolean(), nullable=False, server_default=sa.text("0"), comment="是否为平台认证自然观察者"))
    op.add_column("observations", sa.Column("verification_status", sa.String(20), nullable=False, server_default="pending", comment="鉴定状态 pending/confirmed/rejected"))
    op.add_column("observations", sa.Column("verified_at", sa.DateTime(), nullable=True, comment="最终确认时间"))
    op.create_index("ix_observations_user_created", "observations", ["user_id", "created_at"])
    op.create_index("ix_observations_verification_status", "observations", ["verification_status"])


def downgrade() -> None:
    op.drop_index("ix_observations_verification_status", table_name="observations")
    op.drop_index("ix_observations_user_created", table_name="observations")
    op.drop_column("observations", "verified_at")
    op.drop_column("observations", "verification_status")
    op.drop_column("users", "is_verified_observer")
    op.drop_column("users", "membership_title")
    op.drop_column("users", "location_name")
    op.drop_column("users", "cover_url")
