import uuid
from datetime import datetime

from sqlalchemy import JSON, Boolean, Column, DateTime, ForeignKey, Index, Integer, Numeric, String, Text, UniqueConstraint
from sqlalchemy.orm import relationship

from app.database import Base


def uuid4() -> str:
    return str(uuid.uuid4())


class PostImage(Base):
    __tablename__ = "post_images"
    __table_args__ = (UniqueConstraint("post_id", "sort_order", name="uq_post_images_post_order"), {"comment": "社区动态图片表：一条动态可包含多张有序图片"})
    id = Column(String(36), primary_key=True, default=uuid4, comment="图片记录唯一标识 UUID")
    post_id = Column(String(36), ForeignKey("posts.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="所属动态 ID")
    storage_url = Column(String(500), nullable=False, comment="原始图片访问地址")
    thumbnail_url = Column(String(500), nullable=True, comment="缩略图访问地址")
    width = Column(Integer, nullable=True, comment="原图宽度，单位像素")
    height = Column(Integer, nullable=True, comment="原图高度，单位像素")
    sort_order = Column(Integer, nullable=False, default=0, comment="动态内图片排序，从 0 开始")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="创建时间")
    post = relationship("Post", back_populates="images")


class Topic(Base):
    __tablename__ = "community_topics"
    __table_args__ = {"comment": "社区话题表：承载热门话题、专题页和动态聚合"}
    id = Column(String(36), primary_key=True, default=uuid4, comment="话题唯一标识 UUID")
    name = Column(String(100), nullable=False, comment="话题显示名称")
    slug = Column(String(120), nullable=False, unique=True, index=True, comment="话题路由唯一标识")
    description = Column(Text, nullable=True, comment="话题介绍")
    cover_url = Column(String(500), nullable=True, comment="话题封面地址")
    posts_count = Column(Integer, nullable=False, default=0, comment="话题动态数量缓存")
    is_featured = Column(Boolean, nullable=False, default=False, comment="是否在社区首页推荐")
    sort_order = Column(Integer, nullable=False, default=0, comment="推荐排序，数值越小越靠前")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False, comment="更新时间")
    posts = relationship("PostTopic", back_populates="topic", cascade="all, delete-orphan")


class PostTopic(Base):
    __tablename__ = "post_topics"
    __table_args__ = (UniqueConstraint("post_id", "topic_id", name="uq_post_topics_post_topic"), {"comment": "动态与话题多对多关联表"})
    id = Column(String(36), primary_key=True, default=uuid4, comment="关联记录唯一标识 UUID")
    post_id = Column(String(36), ForeignKey("posts.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="动态 ID")
    topic_id = Column(String(36), ForeignKey("community_topics.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="话题 ID")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="关联创建时间")
    post = relationship("Post", back_populates="topics")
    topic = relationship("Topic", back_populates="posts")


class PostSpecies(Base):
    __tablename__ = "post_species"
    __table_args__ = (UniqueConstraint("post_id", "species_id", name="uq_post_species_post_species"), {"comment": "动态物种标注表：将社区内容关联到标准物种库"})
    id = Column(String(36), primary_key=True, default=uuid4, comment="标注记录唯一标识 UUID")
    post_id = Column(String(36), ForeignKey("posts.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="动态 ID")
    species_id = Column(String(36), ForeignKey("species.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="物种 ID")
    confidence_score = Column(Numeric(5, 4), nullable=True, comment="AI 或人工标注置信度 0-1")
    is_primary = Column(Boolean, nullable=False, default=False, comment="是否为动态中的主要物种")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="标注创建时间")
    post = relationship("Post", back_populates="species_tags")


class PostLike(Base):
    __tablename__ = "post_likes"
    __table_args__ = (UniqueConstraint("post_id", "user_id", name="uq_post_likes_post_user"), {"comment": "动态点赞关系表，同一用户只能点赞一次"})
    id = Column(String(36), primary_key=True, default=uuid4, comment="点赞记录唯一标识 UUID")
    post_id = Column(String(36), ForeignKey("posts.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="被点赞动态 ID")
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="点赞用户 ID")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="点赞时间")


class PostFavorite(Base):
    __tablename__ = "post_favorites"
    __table_args__ = (UniqueConstraint("post_id", "user_id", name="uq_post_favorites_post_user"), {"comment": "动态收藏关系表，同一用户只能收藏一次"})
    id = Column(String(36), primary_key=True, default=uuid4, comment="收藏记录唯一标识 UUID")
    post_id = Column(String(36), ForeignKey("posts.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="被收藏动态 ID")
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="收藏用户 ID")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="收藏时间")


class UserFollow(Base):
    __tablename__ = "user_follows"
    __table_args__ = (UniqueConstraint("follower_id", "following_id", name="uq_user_follows_pair"), Index("ix_user_follows_following_created", "following_id", "created_at"), {"comment": "用户关注关系表"})
    id = Column(String(36), primary_key=True, default=uuid4, comment="关注记录唯一标识 UUID")
    follower_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="发起关注的用户 ID")
    following_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="被关注用户 ID")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="关注时间")


class CommunityEvent(Base):
    __tablename__ = "community_events"
    __table_args__ = (Index("ix_community_events_status_start", "status", "starts_at"), {"comment": "社区线下及线上活动表"})
    id = Column(String(36), primary_key=True, default=uuid4, comment="活动唯一标识 UUID")
    organizer_id = Column(String(36), ForeignKey("users.id", ondelete="SET NULL", onupdate="CASCADE"), nullable=True, comment="活动组织者用户 ID")
    title = Column(String(200), nullable=False, comment="活动标题")
    subtitle = Column(String(300), nullable=True, comment="活动副标题")
    summary = Column(Text, nullable=True, comment="活动摘要")
    description = Column(Text, nullable=True, comment="活动完整介绍")
    cover_url = Column(String(500), nullable=True, comment="活动封面地址")
    city = Column(String(100), nullable=True, comment="活动城市")
    venue = Column(String(300), nullable=True, comment="活动地点")
    event_type = Column(String(40), nullable=False, default="nature_observation", comment="活动类型 nature_observation/workshop/lecture/volunteer")
    participation_mode = Column(String(20), nullable=False, default="offline", comment="参与方式 offline/online/hybrid")
    tags = Column(JSON, nullable=True, comment="活动标签 JSON 数组")
    latitude = Column(Numeric(10, 7), nullable=True, comment="活动地点纬度")
    longitude = Column(Numeric(10, 7), nullable=True, comment="活动地点经度")
    starts_at = Column(DateTime, nullable=False, comment="活动开始时间")
    ends_at = Column(DateTime, nullable=False, comment="活动结束时间")
    registration_deadline = Column(DateTime, nullable=True, comment="报名截止时间")
    capacity = Column(Integer, nullable=True, comment="活动人数上限，NULL 表示不限")
    registrations_count = Column(Integer, nullable=False, default=0, comment="已成功报名人数缓存")
    favorites_count = Column(Integer, nullable=False, default=0, comment="活动收藏人数缓存")
    fee_amount = Column(Numeric(10, 2), nullable=False, default=0, comment="活动费用金额")
    fee_currency = Column(String(10), nullable=False, default="CNY", comment="费用币种")
    fee_note = Column(String(200), nullable=True, comment="费用补充说明")
    audience = Column(String(500), nullable=True, comment="适合人群说明")
    contact_text = Column(String(300), nullable=True, comment="活动咨询联系方式")
    organization_id = Column(String(36), ForeignKey("community_organizations.id", ondelete="SET NULL", onupdate="CASCADE"), nullable=True, index=True, comment="主办机构 ID")
    status = Column(String(20), nullable=False, default="published", comment="活动状态 draft/published/cancelled/finished")
    is_featured = Column(Boolean, nullable=False, default=False, comment="是否在社区首页推荐")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False, comment="更新时间")
    registrations = relationship("EventRegistration", back_populates="event", cascade="all, delete-orphan")
    organization = relationship("CommunityOrganization", back_populates="events")
    schedule_items = relationship("EventScheduleItem", back_populates="event", cascade="all, delete-orphan", order_by="EventScheduleItem.sort_order")
    highlights = relationship("EventHighlight", back_populates="event", cascade="all, delete-orphan", order_by="EventHighlight.sort_order")


class EventRegistration(Base):
    __tablename__ = "event_registrations"
    __table_args__ = (UniqueConstraint("event_id", "user_id", name="uq_event_registrations_event_user"), {"comment": "社区活动报名表，记录报名、取消、签到和候补状态"})
    id = Column(String(36), primary_key=True, default=uuid4, comment="报名记录唯一标识 UUID")
    event_id = Column(String(36), ForeignKey("community_events.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="活动 ID")
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="报名用户 ID")
    status = Column(String(20), nullable=False, default="registered", comment="报名状态 registered/cancelled/waitlisted/checked_in")
    registered_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="首次报名时间")
    cancelled_at = Column(DateTime, nullable=True, comment="取消报名时间")
    checked_in_at = Column(DateTime, nullable=True, comment="活动签到时间")
    event = relationship("CommunityEvent", back_populates="registrations")


class CommunityOrganization(Base):
    __tablename__ = "community_organizations"
    __table_args__ = {"comment": "自然活动主办机构表"}
    id = Column(String(36), primary_key=True, default=uuid4, comment="机构唯一标识 UUID")
    name = Column(String(200), nullable=False, comment="机构名称")
    avatar_url = Column(String(500), nullable=True, comment="机构头像或徽标")
    summary = Column(String(500), nullable=True, comment="机构简介")
    is_verified = Column(Boolean, nullable=False, default=False, comment="是否通过平台认证")
    events_count = Column(Integer, nullable=False, default=0, comment="已组织活动数缓存")
    participants_count = Column(Integer, nullable=False, default=0, comment="累计参与人数缓存")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False, comment="更新时间")
    events = relationship("CommunityEvent", back_populates="organization")


class EventScheduleItem(Base):
    __tablename__ = "event_schedule_items"
    __table_args__ = (UniqueConstraint("event_id", "sort_order", name="uq_event_schedule_order"), {"comment": "活动流程节点表"})
    id = Column(String(36), primary_key=True, default=uuid4, comment="流程节点 UUID")
    event_id = Column(String(36), ForeignKey("community_events.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="活动 ID")
    time_label = Column(String(40), nullable=False, comment="流程时间显示文本")
    title = Column(String(120), nullable=False, comment="流程标题")
    description = Column(String(300), nullable=True, comment="流程说明")
    icon_key = Column(String(40), nullable=True, comment="前端图标语义键")
    sort_order = Column(Integer, nullable=False, default=0, comment="排序序号")
    event = relationship("CommunityEvent", back_populates="schedule_items")


class EventHighlight(Base):
    __tablename__ = "event_highlights"
    __table_args__ = (UniqueConstraint("event_id", "sort_order", name="uq_event_highlight_order"), {"comment": "活动亮点表"})
    id = Column(String(36), primary_key=True, default=uuid4, comment="亮点 UUID")
    event_id = Column(String(36), ForeignKey("community_events.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="活动 ID")
    title = Column(String(120), nullable=False, comment="亮点标题")
    description = Column(String(300), nullable=True, comment="亮点说明")
    icon_key = Column(String(40), nullable=True, comment="前端图标语义键")
    sort_order = Column(Integer, nullable=False, default=0, comment="排序序号")
    event = relationship("CommunityEvent", back_populates="highlights")


class EventFavorite(Base):
    __tablename__ = "event_favorites"
    __table_args__ = (UniqueConstraint("event_id", "user_id", name="uq_event_favorites_event_user"), {"comment": "活动收藏关系表"})
    id = Column(String(36), primary_key=True, default=uuid4, comment="收藏 UUID")
    event_id = Column(String(36), ForeignKey("community_events.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="活动 ID")
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="用户 ID")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="收藏时间")


class EventInquiry(Base):
    __tablename__ = "event_inquiries"
    __table_args__ = {"comment": "活动咨询与后台回复表"}
    id = Column(String(36), primary_key=True, default=uuid4, comment="咨询 UUID")
    event_id = Column(String(36), ForeignKey("community_events.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="活动 ID")
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="咨询用户 ID")
    content = Column(Text, nullable=False, comment="咨询内容")
    status = Column(String(20), nullable=False, default="open", comment="处理状态 open/replied/closed")
    reply = Column(Text, nullable=True, comment="后台回复内容")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, comment="咨询时间")
    replied_at = Column(DateTime, nullable=True, comment="回复时间")


class DirectMessage(Base):
    __tablename__ = "direct_messages"
    __table_args__ = {"comment": "社区用户私信表：保存自然观察者之间的一对一消息"}
    id = Column(String(36), primary_key=True, default=uuid4, comment="私信唯一标识 UUID")
    sender_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="发送者用户 ID")
    receiver_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE", onupdate="CASCADE"), nullable=False, index=True, comment="接收者用户 ID")
    content = Column(Text, nullable=False, comment="私信正文")
    status = Column(String(20), nullable=False, default="sent", comment="消息状态 sent/read")
    created_at = Column(DateTime, default=datetime.utcnow, nullable=False, index=True, comment="发送时间")
    read_at = Column(DateTime, nullable=True, comment="接收者阅读时间")
