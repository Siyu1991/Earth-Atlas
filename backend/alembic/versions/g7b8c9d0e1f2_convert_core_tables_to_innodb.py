"""核心业务表转换为 InnoDB 并建立物理外键

Revision ID: g7b8c9d0e1f2
Revises: f6a7b8c9d0e1
Create Date: 2026-08-11 00:00:00
"""
from alembic import op


revision = "g7b8c9d0e1f2"
down_revision = "f6a7b8c9d0e1"
branch_labels = None
depends_on = None


CORE_TABLES = (
    "users",
    "species",
    "achievements",
    "missions",
    "observations",
    "relationships",
    "knowledge_graph_nodes",
    "knowledge_graph_edges",
    "posts",
    "comments",
    "user_achievements",
    "user_missions",
)


FOREIGN_KEYS = (
    ("fk_observations_user_id", "observations", "users", ["user_id"], ["id"], None),
    ("fk_observations_species_id", "observations", "species", ["species_id"], ["id"], "SET NULL"),
    ("fk_relationships_species_a_id", "relationships", "species", ["species_a_id"], ["id"], "CASCADE"),
    ("fk_relationships_species_b_id", "relationships", "species", ["species_b_id"], ["id"], "CASCADE"),
    ("fk_user_achievements_user_id", "user_achievements", "users", ["user_id"], ["id"], "CASCADE"),
    ("fk_user_achievements_achievement_id", "user_achievements", "achievements", ["achievement_id"], ["id"], "CASCADE"),
    ("fk_user_missions_user_id", "user_missions", "users", ["user_id"], ["id"], "CASCADE"),
    ("fk_user_missions_mission_id", "user_missions", "missions", ["mission_id"], ["id"], "CASCADE"),
    ("fk_posts_user_id", "posts", "users", ["user_id"], ["id"], None),
    ("fk_posts_observation_id", "posts", "observations", ["observation_id"], ["id"], "SET NULL"),
    ("fk_comments_post_id", "comments", "posts", ["post_id"], ["id"], "CASCADE"),
    ("fk_comments_user_id", "comments", "users", ["user_id"], ["id"], None),
    ("fk_knowledge_nodes_species_id", "knowledge_graph_nodes", "species", ["species_id"], ["id"], "SET NULL"),
    ("fk_knowledge_edges_source_id", "knowledge_graph_edges", "knowledge_graph_nodes", ["source_id"], ["id"], "CASCADE"),
    ("fk_knowledge_edges_target_id", "knowledge_graph_edges", "knowledge_graph_nodes", ["target_id"], ["id"], "CASCADE"),
    ("fk_species_assets_species_id", "species_assets", "species", ["species_id"], ["id"], "CASCADE"),
    ("fk_species_distributions_species_id", "species_distributions", "species", ["species_id"], ["id"], "CASCADE"),
)


def upgrade() -> None:
    # MySQL 的 ENGINE 转换会重建表；显式保持项目现有字符集与排序规则。
    for table in CORE_TABLES:
        op.execute(f"ALTER TABLE `{table}` ENGINE=InnoDB, DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")

    # 历史演示观测引用了已重建的物种 UUID；名称可唯一匹配时修复到当前物种。
    op.execute(
        """
        UPDATE observations AS o
        INNER JOIN species AS s
          ON LOWER(s.common_name) = LOWER(o.identified_species_name)
          OR LOWER(s.common_name_zh) = LOWER(o.identified_species_name)
          OR LOWER(s.scientific_name) = LOWER(o.identified_species_name)
        LEFT JOIN species AS old_species ON old_species.id = o.species_id
        SET o.species_id = s.id
        WHERE o.species_id IS NOT NULL AND old_species.id IS NULL
        """
    )

    for name, source, referent, local_cols, remote_cols, ondelete in FOREIGN_KEYS:
        op.create_foreign_key(
            name,
            source,
            referent,
            local_cols,
            remote_cols,
            ondelete=ondelete,
            onupdate="CASCADE",
        )


def downgrade() -> None:
    for name, source, *_ in reversed(FOREIGN_KEYS):
        op.drop_constraint(name, source, type_="foreignkey")
    for table in reversed(CORE_TABLES):
        op.execute(f"ALTER TABLE `{table}` ENGINE=MyISAM, DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci")
