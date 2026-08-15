"""扩展自然任务、保护行动与社区活动领域

Revision ID: j0e1f2a3b4c5
Revises: i9d0e1f2a3b4
"""
from alembic import op
import sqlalchemy as sa

revision = "j0e1f2a3b4c5"
down_revision = "i9d0e1f2a3b4"
branch_labels = None
depends_on = None


def _has_table(name: str) -> bool:
    return sa.inspect(op.get_bind()).has_table(name)


def _has_column(table: str, name: str) -> bool:
    return any(item["name"] == name for item in sa.inspect(op.get_bind()).get_columns(table))


def _add_columns(table: str, columns: list[sa.Column]) -> None:
    for column in columns:
        if not _has_column(table, column.name):
            op.add_column(table, column)


def upgrade() -> None:
    if not _has_table("community_organizations"):
        op.create_table(
            "community_organizations",
            sa.Column("id", sa.String(36), primary_key=True, comment="机构唯一标识 UUID"),
            sa.Column("name", sa.String(200), nullable=False, comment="机构名称"),
            sa.Column("avatar_url", sa.String(500), comment="机构头像或徽标"),
            sa.Column("summary", sa.String(500), comment="机构简介"),
            sa.Column("is_verified", sa.Boolean(), nullable=False, server_default=sa.text("0"), comment="是否通过平台认证"),
            sa.Column("events_count", sa.Integer(), nullable=False, server_default="0", comment="已组织活动数缓存"),
            sa.Column("participants_count", sa.Integer(), nullable=False, server_default="0", comment="累计参与人数缓存"),
            sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP"), comment="创建时间"),
            sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP"), comment="更新时间"),
            comment="自然活动主办机构表",
        )

    _add_columns("missions", [
        sa.Column("slug", sa.String(220), nullable=True, comment="任务路由唯一标识"),
        sa.Column("summary", sa.String(500), nullable=True, comment="任务卡片摘要"),
        sa.Column("category", sa.String(40), nullable=False, server_default="other", comment="任务分类"),
        sa.Column("scope_type", sa.String(20), nullable=False, server_default="national", comment="任务地域范围"),
        sa.Column("region_label", sa.String(200), nullable=True, comment="任务地域展示文本"),
        sa.Column("status", sa.String(20), nullable=False, server_default="active", comment="任务状态"),
        sa.Column("is_featured", sa.Boolean(), nullable=False, server_default=sa.text("0"), comment="是否精选任务"),
        sa.Column("is_long_term", sa.Boolean(), nullable=False, server_default=sa.text("0"), comment="是否长期任务"),
        sa.Column("participants_count", sa.Integer(), nullable=False, server_default="0", comment="参与人数缓存"),
        sa.Column("records_count", sa.Integer(), nullable=False, server_default="0", comment="观察记录数缓存"),
        sa.Column("covered_regions_count", sa.Integer(), nullable=False, server_default="0", comment="覆盖地区数缓存"),
        sa.Column("progress_percent", sa.Integer(), nullable=False, server_default="0", comment="总体进度百分比"),
        sa.Column("organizer_name", sa.String(200), nullable=True, comment="组织方名称"),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP"), comment="更新时间"),
    ])
    op.create_index("ix_missions_slug", "missions", ["slug"], unique=True)
    op.create_index("ix_missions_status_category", "missions", ["status", "category"])

    _add_columns("user_missions", [
        sa.Column("status", sa.String(20), nullable=False, server_default="joined", comment="参与状态 joined/completed/withdrawn"),
        sa.Column("joined_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP"), comment="加入时间"),
        sa.Column("updated_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP"), comment="更新时间"),
    ])
    op.create_unique_constraint("uq_user_missions_user_mission", "user_missions", ["user_id", "mission_id"])

    _add_columns("community_events", [
        sa.Column("subtitle", sa.String(300), nullable=True, comment="活动副标题"),
        sa.Column("description", sa.Text(), nullable=True, comment="活动完整介绍"),
        sa.Column("event_type", sa.String(40), nullable=False, server_default="nature_observation", comment="活动类型"),
        sa.Column("participation_mode", sa.String(20), nullable=False, server_default="offline", comment="参与方式"),
        sa.Column("tags", sa.JSON(), nullable=True, comment="活动标签 JSON 数组"),
        sa.Column("favorites_count", sa.Integer(), nullable=False, server_default="0", comment="活动收藏人数缓存"),
        sa.Column("fee_amount", sa.Numeric(10, 2), nullable=False, server_default="0", comment="活动费用金额"),
        sa.Column("fee_currency", sa.String(10), nullable=False, server_default="CNY", comment="费用币种"),
        sa.Column("fee_note", sa.String(200), nullable=True, comment="费用补充说明"),
        sa.Column("audience", sa.String(500), nullable=True, comment="适合人群说明"),
        sa.Column("contact_text", sa.String(300), nullable=True, comment="活动咨询联系方式"),
        sa.Column("organization_id", sa.String(36), nullable=True, comment="主办机构 ID"),
    ])
    op.create_index("ix_community_events_organization_id", "community_events", ["organization_id"])
    op.create_foreign_key("fk_community_events_organization", "community_events", "community_organizations", ["organization_id"], ["id"], ondelete="SET NULL", onupdate="CASCADE")

    if not _has_table("event_schedule_items"):
        op.create_table("event_schedule_items",
            sa.Column("id", sa.String(36), primary_key=True, comment="流程节点 UUID"),
            sa.Column("event_id", sa.String(36), sa.ForeignKey("community_events.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, comment="活动 ID"),
            sa.Column("time_label", sa.String(40), nullable=False, comment="流程时间显示文本"),
            sa.Column("title", sa.String(120), nullable=False, comment="流程标题"),
            sa.Column("description", sa.String(300), comment="流程说明"),
            sa.Column("icon_key", sa.String(40), comment="前端图标语义键"),
            sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0", comment="排序序号"),
            sa.UniqueConstraint("event_id", "sort_order", name="uq_event_schedule_order"), comment="活动流程节点表")
        op.create_index("ix_event_schedule_items_event_id", "event_schedule_items", ["event_id"])

    if not _has_table("event_highlights"):
        op.create_table("event_highlights",
            sa.Column("id", sa.String(36), primary_key=True, comment="亮点 UUID"),
            sa.Column("event_id", sa.String(36), sa.ForeignKey("community_events.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, comment="活动 ID"),
            sa.Column("title", sa.String(120), nullable=False, comment="亮点标题"),
            sa.Column("description", sa.String(300), comment="亮点说明"),
            sa.Column("icon_key", sa.String(40), comment="前端图标语义键"),
            sa.Column("sort_order", sa.Integer(), nullable=False, server_default="0", comment="排序序号"),
            sa.UniqueConstraint("event_id", "sort_order", name="uq_event_highlight_order"), comment="活动亮点表")
        op.create_index("ix_event_highlights_event_id", "event_highlights", ["event_id"])

    for table, comment in (("event_favorites", "活动收藏关系表"), ("event_inquiries", "活动咨询与后台回复表")):
        if _has_table(table):
            continue
        if table == "event_favorites":
            op.create_table(table,
                sa.Column("id", sa.String(36), primary_key=True, comment="收藏 UUID"),
                sa.Column("event_id", sa.String(36), sa.ForeignKey("community_events.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, comment="活动 ID"),
                sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, comment="用户 ID"),
                sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP"), comment="收藏时间"),
                sa.UniqueConstraint("event_id", "user_id", name="uq_event_favorites_event_user"), comment=comment)
        else:
            op.create_table(table,
                sa.Column("id", sa.String(36), primary_key=True, comment="咨询 UUID"),
                sa.Column("event_id", sa.String(36), sa.ForeignKey("community_events.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, comment="活动 ID"),
                sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, comment="咨询用户 ID"),
                sa.Column("content", sa.Text(), nullable=False, comment="咨询内容"),
                sa.Column("status", sa.String(20), nullable=False, server_default="open", comment="处理状态"),
                sa.Column("reply", sa.Text(), comment="后台回复内容"),
                sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.text("CURRENT_TIMESTAMP"), comment="咨询时间"),
                sa.Column("replied_at", sa.DateTime(), comment="回复时间"), comment=comment)
        op.create_index(f"ix_{table}_event_id", table, ["event_id"])
        op.create_index(f"ix_{table}_user_id", table, ["user_id"])


def downgrade() -> None:
    for table in ("event_inquiries", "event_favorites", "event_highlights", "event_schedule_items"):
        if _has_table(table):
            op.drop_table(table)
    if _has_column("community_events", "organization_id"):
        op.drop_constraint("fk_community_events_organization", "community_events", type_="foreignkey")
    for name in ("organization_id", "contact_text", "audience", "fee_note", "fee_currency", "fee_amount", "favorites_count", "tags", "participation_mode", "event_type", "description", "subtitle"):
        if _has_column("community_events", name): op.drop_column("community_events", name)
    for name in ("updated_at", "joined_at", "status"):
        if _has_column("user_missions", name): op.drop_column("user_missions", name)
    for name in ("updated_at", "organizer_name", "progress_percent", "covered_regions_count", "records_count", "participants_count", "is_long_term", "is_featured", "status", "region_label", "scope_type", "category", "summary", "slug"):
        if _has_column("missions", name): op.drop_column("missions", name)
    if _has_table("community_organizations"): op.drop_table("community_organizations")
