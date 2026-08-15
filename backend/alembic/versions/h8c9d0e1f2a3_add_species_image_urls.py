"""补齐物种多图片字段。

Revision ID: h8c9d0e1f2a3
Revises: g7b8c9d0e1f2
"""

from alembic import op
import sqlalchemy as sa


revision = "h8c9d0e1f2a3"
down_revision = "g7b8c9d0e1f2"
branch_labels = None
depends_on = None


def _has_column(table_name: str, column_name: str) -> bool:
    inspector = sa.inspect(op.get_bind())
    return any(column["name"] == column_name for column in inspector.get_columns(table_name))


def upgrade() -> None:
    # 部分历史数据库曾手工加入该字段；幂等判断可兼容这些已有环境。
    if not _has_column("species", "image_urls"):
        op.add_column(
            "species",
            sa.Column(
                "image_urls",
                sa.JSON(),
                nullable=True,
                comment="物种图片 URL 列表 (JSON 数组，支持多图片)",
            ),
        )


def downgrade() -> None:
    if _has_column("species", "image_urls"):
        op.drop_column("species", "image_urls")
