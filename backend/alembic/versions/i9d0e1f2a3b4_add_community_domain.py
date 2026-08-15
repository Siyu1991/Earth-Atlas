"""新增社区领域完整数据结构

Revision ID: i9d0e1f2a3b4
Revises: h8c9d0e1f2a3
"""

from alembic import op
import sqlalchemy as sa


revision = "i9d0e1f2a3b4"
down_revision = "h8c9d0e1f2a3"
branch_labels = None
depends_on = None


def _has_table(name: str) -> bool:
    return sa.inspect(op.get_bind()).has_table(name)


def _has_column(table: str, name: str) -> bool:
    return any(column["name"] == name for column in sa.inspect(op.get_bind()).get_columns(table))


def upgrade() -> None:
    post_columns = [
        ("location_name", sa.String(200), True, None, "动态展示地点"),
        ("visibility", sa.String(20), False, "public", "可见范围 public/followers/private"),
        ("status", sa.String(20), False, "published", "状态 draft/pending/published/hidden/removed"),
        ("is_featured", sa.Boolean(), False, "0", "是否为社区精选"),
        ("published_at", sa.DateTime(), True, None, "正式发布时间"),
        ("favorites_count", sa.Integer(), False, "0", "收藏总数缓存"),
        ("shares_count", sa.Integer(), False, "0", "分享总数缓存"),
        ("updated_at", sa.DateTime(), False, sa.text("CURRENT_TIMESTAMP"), "更新时间"),
    ]
    for name, type_, nullable, default, comment in post_columns:
        if not _has_column("posts", name):
            op.add_column("posts", sa.Column(name, type_, nullable=nullable, server_default=default, comment=comment))

    comment_columns = [
        ("parent_id", sa.String(36), True, None, "父评论 ID"),
        ("likes_count", sa.Integer(), False, "0", "评论点赞总数缓存"),
        ("status", sa.String(20), False, "published", "状态 published/hidden/removed"),
        ("updated_at", sa.DateTime(), False, sa.text("CURRENT_TIMESTAMP"), "更新时间"),
    ]
    for name, type_, nullable, default, comment in comment_columns:
        if not _has_column("comments", name):
            op.add_column("comments", sa.Column(name, type_, nullable=nullable, server_default=default, comment=comment))
    op.create_foreign_key("fk_comments_parent", "comments", "comments", ["parent_id"], ["id"], ondelete="CASCADE", onupdate="CASCADE")

    op.create_table("post_images",
        sa.Column("id", sa.String(36), primary_key=True, comment="图片记录唯一标识 UUID"),
        sa.Column("post_id", sa.String(36), sa.ForeignKey("posts.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="所属动态 ID"),
        sa.Column("storage_url", sa.String(500), nullable=False, comment="原始图片访问地址"),
        sa.Column("thumbnail_url", sa.String(500), nullable=True, comment="缩略图访问地址"),
        sa.Column("width", sa.Integer, nullable=True, comment="原图宽度，单位像素"),
        sa.Column("height", sa.Integer, nullable=True, comment="原图高度，单位像素"),
        sa.Column("sort_order", sa.Integer, nullable=False, server_default="0", comment="动态内图片排序"),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now(), comment="创建时间"),
        sa.UniqueConstraint("post_id", "sort_order", name="uq_post_images_post_order"), comment="社区动态图片表")
    op.create_table("community_topics",
        sa.Column("id", sa.String(36), primary_key=True), sa.Column("name", sa.String(100), nullable=False),
        sa.Column("slug", sa.String(120), nullable=False, unique=True, index=True), sa.Column("description", sa.Text),
        sa.Column("cover_url", sa.String(500)), sa.Column("posts_count", sa.Integer, nullable=False, server_default="0"),
        sa.Column("is_featured", sa.Boolean, nullable=False, server_default="0"), sa.Column("sort_order", sa.Integer, nullable=False, server_default="0"),
        sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()), sa.Column("updated_at", sa.DateTime, nullable=False, server_default=sa.func.now()), comment="社区话题表")
    op.create_table("post_topics", sa.Column("id", sa.String(36), primary_key=True), sa.Column("post_id", sa.String(36), sa.ForeignKey("posts.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True), sa.Column("topic_id", sa.String(36), sa.ForeignKey("community_topics.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True), sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()), sa.UniqueConstraint("post_id", "topic_id", name="uq_post_topics_post_topic"), comment="动态话题关联表")
    op.create_table("post_species", sa.Column("id", sa.String(36), primary_key=True), sa.Column("post_id", sa.String(36), sa.ForeignKey("posts.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True), sa.Column("species_id", sa.String(36), sa.ForeignKey("species.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True), sa.Column("confidence_score", sa.Numeric(5, 4)), sa.Column("is_primary", sa.Boolean, nullable=False, server_default="0"), sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()), sa.UniqueConstraint("post_id", "species_id", name="uq_post_species_post_species"), comment="动态物种标注表")
    for table, unique_name, table_comment in (("post_likes", "uq_post_likes_post_user", "动态点赞关系表"), ("post_favorites", "uq_post_favorites_post_user", "动态收藏关系表")):
        op.create_table(table, sa.Column("id", sa.String(36), primary_key=True), sa.Column("post_id", sa.String(36), sa.ForeignKey("posts.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True), sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True), sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()), sa.UniqueConstraint("post_id", "user_id", name=unique_name), comment=table_comment)
    op.create_table("user_follows", sa.Column("id", sa.String(36), primary_key=True), sa.Column("follower_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True), sa.Column("following_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True), sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()), sa.UniqueConstraint("follower_id", "following_id", name="uq_user_follows_pair"), comment="用户关注关系表")
    op.create_table("community_events", sa.Column("id", sa.String(36), primary_key=True), sa.Column("organizer_id", sa.String(36), sa.ForeignKey("users.id", ondelete="SET NULL", onupdate="CASCADE")), sa.Column("title", sa.String(200), nullable=False), sa.Column("summary", sa.Text), sa.Column("cover_url", sa.String(500)), sa.Column("city", sa.String(100)), sa.Column("venue", sa.String(300)), sa.Column("latitude", sa.Numeric(10, 7)), sa.Column("longitude", sa.Numeric(10, 7)), sa.Column("starts_at", sa.DateTime, nullable=False), sa.Column("ends_at", sa.DateTime, nullable=False), sa.Column("registration_deadline", sa.DateTime), sa.Column("capacity", sa.Integer), sa.Column("registrations_count", sa.Integer, nullable=False, server_default="0"), sa.Column("status", sa.String(20), nullable=False, server_default="published"), sa.Column("is_featured", sa.Boolean, nullable=False, server_default="0"), sa.Column("created_at", sa.DateTime, nullable=False, server_default=sa.func.now()), sa.Column("updated_at", sa.DateTime, nullable=False, server_default=sa.func.now()), comment="社区活动表")
    op.create_table("event_registrations", sa.Column("id", sa.String(36), primary_key=True), sa.Column("event_id", sa.String(36), sa.ForeignKey("community_events.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True), sa.Column("user_id", sa.String(36), sa.ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True), sa.Column("status", sa.String(20), nullable=False, server_default="registered"), sa.Column("registered_at", sa.DateTime, nullable=False, server_default=sa.func.now()), sa.Column("cancelled_at", sa.DateTime), sa.Column("checked_in_at", sa.DateTime), sa.UniqueConstraint("event_id", "user_id", name="uq_event_registrations_event_user"), comment="社区活动报名表")


def downgrade() -> None:
    for table in ("event_registrations", "community_events", "user_follows", "post_favorites", "post_likes", "post_species", "post_topics", "community_topics", "post_images"):
        if _has_table(table): op.drop_table(table)
    op.drop_constraint("fk_comments_parent", "comments", type_="foreignkey")
    for name in ("updated_at", "status", "likes_count", "parent_id"):
        if _has_column("comments", name): op.drop_column("comments", name)
    for name in ("updated_at", "shares_count", "favorites_count", "published_at", "is_featured", "status", "visibility", "location_name"):
        if _has_column("posts", name): op.drop_column("posts", name)
