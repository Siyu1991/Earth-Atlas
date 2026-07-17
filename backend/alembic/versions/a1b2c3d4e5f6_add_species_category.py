"""add species category column

Revision ID: a1b2c3d4e5f6
Revises: c859c2bdb621
Create Date: 2026-06-30 07:33:27
"""
from alembic import op
import sqlalchemy as sa

revision = "a1b2c3d4e5f6"
down_revision = "c859c2bdb621"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column(
        "species",
        sa.Column(
            "category",
            sa.String(20),
            nullable=False,
            server_default="动物",
            comment="物种大类 (首页导航): 动物 / 植物 / 菌类 / 鱼类 / 昆虫",
        ),
    )
    op.create_index("ix_species_category", "species", ["category"])


def downgrade():
    op.drop_index("ix_species_category", table_name="species")
    op.drop_column("species", "category")
