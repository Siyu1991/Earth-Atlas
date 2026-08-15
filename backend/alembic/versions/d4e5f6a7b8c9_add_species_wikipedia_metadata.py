"""add species Wikipedia and structured habitat metadata

Revision ID: d4e5f6a7b8c9
Revises: a1b2c3d4e5f6
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql


revision: str = "d4e5f6a7b8c9"
down_revision: Union[str, None] = "a1b2c3d4e5f6"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column("species", sa.Column("habitat_details", mysql.JSON(), nullable=True))
    op.add_column("species", sa.Column("geographic_range", sa.Text(), nullable=True))
    op.add_column("species", sa.Column("wikipedia_url", sa.String(500), nullable=True))
    op.add_column("species", sa.Column("wikipedia_page_title", sa.String(255), nullable=True))
    op.add_column("species", sa.Column("wikipedia_revision_id", sa.BigInteger(), nullable=True))
    op.add_column("species", sa.Column("wikipedia_summary", sa.Text(), nullable=True))
    op.add_column("species", sa.Column("wikipedia_summary_zh", sa.Text(), nullable=True))
    op.add_column("species", sa.Column("source_updated_at", sa.DateTime(), nullable=True))
    op.add_column(
        "species",
        sa.Column(
            "updated_at",
            sa.DateTime(),
            nullable=False,
            server_default=sa.text("CURRENT_TIMESTAMP"),
        ),
    )


def downgrade() -> None:
    for column in (
        "updated_at",
        "source_updated_at",
        "wikipedia_summary_zh",
        "wikipedia_summary",
        "wikipedia_revision_id",
        "wikipedia_page_title",
        "wikipedia_url",
        "geographic_range",
        "habitat_details",
    ):
        op.drop_column("species", column)
