"""新增自然观察者私信表

Revision ID: l2g3h4i5j6k7
Revises: k1f2a3b4c5d6
"""
from alembic import op
import sqlalchemy as sa

revision = "l2g3h4i5j6k7"
down_revision = "k1f2a3b4c5d6"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "direct_messages",
        sa.Column("id", sa.String(36), primary_key=True, comment="私信唯一标识 UUID"),
        sa.Column("sender_id", sa.String(36), nullable=False, comment="发送者用户 ID"),
        sa.Column("receiver_id", sa.String(36), nullable=False, comment="接收者用户 ID"),
        sa.Column("content", sa.Text(), nullable=False, comment="私信正文"),
        sa.Column("status", sa.String(20), nullable=False, server_default="sent", comment="消息状态 sent/read"),
        sa.Column("created_at", sa.DateTime(), nullable=False, server_default=sa.func.now(), comment="发送时间"),
        sa.Column("read_at", sa.DateTime(), nullable=True, comment="接收者阅读时间"),
        sa.ForeignKeyConstraint(["sender_id"], ["users.id"], ondelete="CASCADE", onupdate="CASCADE"),
        sa.ForeignKeyConstraint(["receiver_id"], ["users.id"], ondelete="CASCADE", onupdate="CASCADE"),
        comment="社区用户私信表：保存自然观察者之间的一对一消息",
    )
    op.create_index("ix_direct_messages_sender_id", "direct_messages", ["sender_id"])
    op.create_index("ix_direct_messages_receiver_id", "direct_messages", ["receiver_id"])
    op.create_index("ix_direct_messages_created_at", "direct_messages", ["created_at"])
    op.create_index("ix_direct_messages_conversation", "direct_messages", ["sender_id", "receiver_id", "created_at"])


def downgrade() -> None:
    op.drop_index("ix_direct_messages_conversation", table_name="direct_messages")
    op.drop_index("ix_direct_messages_created_at", table_name="direct_messages")
    op.drop_index("ix_direct_messages_receiver_id", table_name="direct_messages")
    op.drop_index("ix_direct_messages_sender_id", table_name="direct_messages")
    op.drop_table("direct_messages")
