"""add species enrichment staging table

Revision ID: e5f6a7b8c9d0
Revises: d4e5f6a7b8c9
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import mysql


revision: str = "e5f6a7b8c9d0"
down_revision: Union[str, None] = "d4e5f6a7b8c9"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "species_enrichment_staging",
        sa.Column("id", sa.BigInteger(), autoincrement=True, nullable=False),
        sa.Column("species_id", sa.String(36), nullable=False),
        sa.Column("scientific_name", sa.String(191), nullable=False),
        sa.Column("wikipedia_page_id", sa.BigInteger(), nullable=False),
        sa.Column("wikipedia_revision_id", sa.BigInteger(), nullable=False),
        sa.Column("wikipedia_page_title", sa.String(255), nullable=False),
        sa.Column("wikipedia_url", sa.String(500), nullable=False),
        sa.Column("payload", mysql.JSON(), nullable=False),
        sa.Column("validation_score", sa.Integer(), nullable=False),
        sa.Column("validation_issues", mysql.JSON(), nullable=True),
        sa.Column("status", sa.String(20), nullable=False),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("fetched_at", sa.DateTime(), nullable=False),
        sa.Column("reviewed_at", sa.DateTime(), nullable=True),
        sa.Column("imported_at", sa.DateTime(), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "species_id",
            "wikipedia_revision_id",
            name="uq_species_enrichment_species_revision",
        ),
        comment="Wikipedia enrichment staging and audit records",
        mysql_engine="InnoDB",
    )
    op.create_index(
        "ix_species_enrichment_staging_species_id",
        "species_enrichment_staging",
        ["species_id"],
    )
    op.create_index(
        "ix_species_enrichment_staging_status",
        "species_enrichment_staging",
        ["status"],
    )


def downgrade() -> None:
    op.drop_index(
        "ix_species_enrichment_staging_status",
        table_name="species_enrichment_staging",
    )
    op.drop_index(
        "ix_species_enrichment_staging_species_id",
        table_name="species_enrichment_staging",
    )
    op.drop_table("species_enrichment_staging")
