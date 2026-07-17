"""initial migration

Revision ID: 001_initial
Revises:
Create Date: 2024-01-01 00:00:00.000000
"""
from alembic import op
import sqlalchemy as sa

revision = "001_initial"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("email", sa.String(255), unique=True, nullable=False, index=True),
        sa.Column("username", sa.String(50), unique=True, nullable=False, index=True),
        sa.Column("display_name", sa.String(100), nullable=True),
        sa.Column("avatar_url", sa.String(500), nullable=True),
        sa.Column("bio", sa.Text, nullable=True),
        sa.Column("password_hash", sa.String(255), nullable=True),
        sa.Column("auth_provider", sa.String(20), nullable=False, server_default="email"),
        sa.Column("auth_provider_id", sa.String(255), nullable=True),
        sa.Column("level", sa.Integer, server_default="1"),
        sa.Column("xp", sa.Integer, server_default="0"),
        sa.Column("total_observations", sa.Integer, server_default="0"),
        sa.Column("latitude", sa.Float, nullable=True),
        sa.Column("longitude", sa.Float, nullable=True),
        sa.Column("is_active", sa.Boolean, server_default="1"),
        sa.Column("is_admin", sa.Boolean, server_default="0"),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
        sa.Column("updated_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "species",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("scientific_name", sa.String(255), unique=True, nullable=False, index=True),
        sa.Column("common_name", sa.String(255), nullable=False),
        sa.Column("common_name_zh", sa.String(255), nullable=True),
        sa.Column("kingdom", sa.String(50), nullable=False, server_default="Animalia"),
        sa.Column("phylum", sa.String(50), nullable=True),
        sa.Column("class_name", sa.String(50), nullable=True),
        sa.Column("order_name", sa.String(50), nullable=True),
        sa.Column("family", sa.String(50), nullable=True),
        sa.Column("genus", sa.String(50), nullable=True),
        sa.Column("conservation_status", sa.String(5), nullable=False, server_default="LC"),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("habitat", sa.Text, nullable=True),
        sa.Column("diet", sa.String(100), nullable=True),
        sa.Column("behavior", sa.Text, nullable=True),
        sa.Column("lifespan", sa.String(50), nullable=True),
        sa.Column("image_url", sa.String(500), nullable=True),
        sa.Column("audio_url", sa.String(500), nullable=True),
        sa.Column("latitude", sa.Float, nullable=True),
        sa.Column("longitude", sa.Float, nullable=True),
        sa.Column("observation_count", sa.Integer, server_default="0"),
        sa.Column("is_featured", sa.Boolean, server_default="0"),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "observations",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("species_id", sa.String(36), sa.ForeignKey("species.id"), nullable=True),
        sa.Column("image_url", sa.String(500), nullable=True),
        sa.Column("latitude", sa.Float, nullable=False),
        sa.Column("longitude", sa.Float, nullable=False),
        sa.Column("address", sa.String(500), nullable=True),
        sa.Column("notes", sa.Text, nullable=True),
        sa.Column("confidence_score", sa.Float, nullable=True),
        sa.Column("ai_identified", sa.Boolean, server_default="0"),
        sa.Column("identified_species_name", sa.String(255), nullable=True),
        sa.Column("weather", sa.String(100), nullable=True),
        sa.Column("temperature", sa.Float, nullable=True),
        sa.Column("likes_count", sa.Integer, server_default="0"),
        sa.Column("comments_count", sa.Integer, server_default="0"),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "relationships",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("species_a_id", sa.String(36), sa.ForeignKey("species.id"), nullable=False),
        sa.Column("species_b_id", sa.String(36), sa.ForeignKey("species.id"), nullable=False),
        sa.Column("relationship_type", sa.String(20), nullable=False),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("evidence_url", sa.String(500), nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "achievements",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("name", sa.String(100), nullable=False),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("icon_url", sa.String(500), nullable=True),
        sa.Column("category", sa.String(20), nullable=False),
        sa.Column("xp_reward", sa.Integer, server_default="0"),
        sa.Column("requirement_count", sa.Integer, server_default="1"),
        sa.Column("requirement_type", sa.String(50), nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "user_achievements",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("achievement_id", sa.String(36), sa.ForeignKey("achievements.id"), nullable=False),
        sa.Column("progress", sa.Integer, server_default="0"),
        sa.Column("earned_at", sa.DateTime, nullable=True),
    )

    op.create_table(
        "missions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("title", sa.String(200), nullable=False),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("image_url", sa.String(500), nullable=True),
        sa.Column("mission_type", sa.String(20), nullable=False),
        sa.Column("target_count", sa.Integer, server_default="10"),
        sa.Column("xp_reward", sa.Integer, server_default="100"),
        sa.Column("start_date", sa.DateTime, nullable=True),
        sa.Column("end_date", sa.DateTime, nullable=True),
        sa.Column("is_active", sa.Boolean, server_default="1"),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "user_missions",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("mission_id", sa.String(36), sa.ForeignKey("missions.id"), nullable=False),
        sa.Column("progress", sa.Integer, server_default="0"),
        sa.Column("completed", sa.Boolean, server_default="0"),
        sa.Column("completed_at", sa.DateTime, nullable=True),
    )

    op.create_table(
        "posts",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("observation_id", sa.String(36), sa.ForeignKey("observations.id"), nullable=True),
        sa.Column("content", sa.Text, nullable=False),
        sa.Column("image_urls", sa.JSON, nullable=True),
        sa.Column("likes_count", sa.Integer, server_default="0"),
        sa.Column("comments_count", sa.Integer, server_default="0"),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "comments",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("post_id", sa.String(36), sa.ForeignKey("posts.id"), nullable=False),
        sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("content", sa.Text, nullable=False),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "knowledge_graph_nodes",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("species_id", sa.String(36), sa.ForeignKey("species.id"), nullable=True),
        sa.Column("node_type", sa.String(20), nullable=False),
        sa.Column("label", sa.String(255), nullable=False),
        sa.Column("properties", sa.JSON, nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )

    op.create_table(
        "knowledge_graph_edges",
        sa.Column("id", sa.String(36), primary_key=True),
        sa.Column("source_id", sa.String(36), sa.ForeignKey("knowledge_graph_nodes.id"), nullable=False),
        sa.Column("target_id", sa.String(36), sa.ForeignKey("knowledge_graph_nodes.id"), nullable=False),
        sa.Column("edge_type", sa.String(20), nullable=False),
        sa.Column("weight", sa.Float, server_default="1.0"),
        sa.Column("properties", sa.JSON, nullable=True),
        sa.Column("created_at", sa.DateTime, server_default=sa.func.now()),
    )


def downgrade() -> None:
    op.drop_table("knowledge_graph_edges")
    op.drop_table("knowledge_graph_nodes")
    op.drop_table("comments")
    op.drop_table("posts")
    op.drop_table("user_missions")
    op.drop_table("missions")
    op.drop_table("user_achievements")
    op.drop_table("achievements")
    op.drop_table("relationships")
    op.drop_table("observations")
    op.drop_table("species")
    op.drop_table("users")
