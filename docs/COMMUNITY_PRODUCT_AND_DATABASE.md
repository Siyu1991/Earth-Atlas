# Earth Atlas 社区产品、交互与数据库设计

## 1. 产品定位

社区用于连接自然观察、物种知识和线下保护行动。首屏遵循“发现内容 → 识别物种 → 参与话题或活动 → 建立关注关系”的主路径；视觉采用白色画布、森林绿、自然摄影和博物插画，与 Explore、Atlas 和拍照识别保持一致。

## 2. 页面结构与交互

| 区域 | 默认内容 | 核心交互 | 数据来源 |
| --- | --- | --- | --- |
| Header | 标题、说明、搜索、通知 | 搜索动态/物种/话题；查看通知 | 搜索服务、通知服务 |
| 顶部导航 | 发现、关注、话题、活动、排行榜 | 切换关注流；定位到话题/活动；显示榜单 | feed/topics/events/leaderboard |
| 保护季横幅 | 黑脸琵鹭保护季 | 跳转推荐活动 | community_events |
| 精选动态 | 作者、图片、物种、话题、互动计数 | 图片预览、关注、点赞、评论、收藏、分享、举报 | posts 及关系表 |
| 热门话题 | 话题封面和帖子数 | 进入话题聚合页 | community_topics、post_topics |
| 推荐活动 | 时间、GPS 地点、人数和报名状态 | 报名、候补、签到 | community_events、event_registrations |
| Bottom TabBar | 探索、图鉴、相机、社区、我的 | 一级页面切换 | 本地路由 |

网络可用时页面调用真实 API；后端未启动或小程序离线预览时使用本地示例内容，所有交互仍保留即时反馈。点赞、收藏和关注使用乐观更新；非鉴权错误会回滚状态，未登录状态可由产品后续统一引导登录。

### 2.1 社区一级页进入的核心二级页面

社区一级页当前规划进入以下 5 类二级页面。它们共同构成社区后续 UI、路由、接口和数据模型设计的主范围：

| 二级页面 | 产品定位 | 核心内容 |
| --- | --- | --- |
| 观察动态详情 | 社区最核心的二级页，承载某一次真实物种观察的完整记录 | 观察者、物种、图片或视频、观察时间、模糊位置、记录说明、互动和评论 |
| 附近观察 | 强调社区内容的地域性及真实自然观察场景 | 地图、当前位置、附近用户观察记录、物种与距离筛选 |
| 自然任务 / 保护行动 | 承接公众科学任务和自然保护行动 | 候鸟调查、外来物种记录、海岸生物调查及任务参与进度 |
| 活动详情 | 展示并承接线下自然与科研活动 | 自然观察、观鸟、科研机构活动、时间地点、主办方和报名信息 |
| 用户 / 自然观察者主页 | 展示观察者身份及其长期自然贡献 | 用户资料、观察记录、物种贡献、生态圈足迹和社区关系 |

当前已完成“观察动态详情”和“附近观察”的高保真 UI 与基础交互；其余二级页面继续按后续逐页确认的 UI 实施。

#### 观察动态详情入口与路由

- 入口：社区首页“精选动态”或“关注动态”的整张动态卡片，包括正文和图片区域。
- 事件隔离：作者头像、物种标签、话题标签、更多、点赞、评论、收藏和分享执行各自操作，不触发整卡跳转。
- 路由：`/pages/community/post?id={post_id}`，使用 `navigateTo` 进入页面栈。
- 导航：详情页隐藏全局 Bottom TabBar，左上角返回社区；直接打开分享链接且无页面栈时使用 `switchTab` 返回社区。
- 详情数据：`GET /api/v1/community/posts/{post_id}`。单条详情额外返回关联观察记录和物种扩展信息，社区信息流接口保持轻量。
- 位置隐私：公开详情接口不下发精确经纬度，仅返回展示地点和位置精度；敏感物种默认使用模糊位置。

#### 附近观察入口与路由

- 入口：社区首页顶部导航的“发现”。
- 路由：`/pages/community/nearby`，使用 `navigateTo` 进入页面栈；该二级页隐藏全局 Bottom TabBar。
- 页面结构：自定义 Header、物种类别筛选、以当前位置为中心的地图、附近观察列表，以及固定的“记录观察 / 我的位置”操作栏。
- 地图交互：获取用户 GPS 后按半径查询；当前位置、1 km 搜索圈、聚合标记、回到当前位置和地图图层均由前端独立渲染，后续可直接把静态底图替换为原生地图组件。
- 列表交互：支持类别、关键词、半径、仅看已鉴定和按最近/距离排序；点击记录进入 `/pages/community/post?id={post_id}`。
- 数据接口：`GET /api/v1/observations/nearby?lat={latitude}&lng={longitude}&radius_km={radius}&limit={limit}`。接口不可向普通用户返回未经模糊处理的敏感物种坐标。
- 离线策略：定位或接口不可用时保留大连辽东湾示例数据，确保 H5、小程序和 App 预览时页面结构与交互完整。
- 地图实现：页面统一使用 `MapCanvas` 和地图服务层，不直接依赖具体厂商；百度地图的跨端 AK、坐标系和降级策略见 `BAIDU_MAP_INTEGRATION.md`。

## 3. 社区数据模型

```mermaid
erDiagram
  USERS ||--o{ POSTS : publishes
  USERS ||--o{ COMMENTS : writes
  POSTS ||--o{ POST_IMAGES : contains
  POSTS ||--o{ COMMENTS : receives
  COMMENTS ||--o{ COMMENTS : replies
  POSTS ||--o{ POST_LIKES : liked_by
  POSTS ||--o{ POST_FAVORITES : saved_by
  USERS ||--o{ POST_LIKES : creates
  USERS ||--o{ POST_FAVORITES : creates
  USERS ||--o{ USER_FOLLOWS : follows
  POSTS ||--o{ POST_TOPICS : tagged
  COMMUNITY_TOPICS ||--o{ POST_TOPICS : aggregates
  POSTS ||--o{ POST_SPECIES : identifies
  SPECIES ||--o{ POST_SPECIES : referenced
  COMMUNITY_EVENTS ||--o{ EVENT_REGISTRATIONS : accepts
  USERS ||--o{ EVENT_REGISTRATIONS : registers
```

### 3.1 核心表

- `posts`：正文、观察记录关联、展示地点、可见范围、审核状态、精选状态和互动计数缓存。
- `post_images`：一条动态多图，包含原图/缩略图、尺寸和排序。唯一约束 `(post_id, sort_order)`。
- `comments`：支持 `parent_id` 楼中楼，状态可独立审核。
- `community_topics`：话题名称、slug、封面、推荐顺序和帖子数缓存。
- `post_topics`：动态与话题多对多，唯一约束 `(post_id, topic_id)`。
- `post_species`：动态与标准物种多对多，可记录置信度和主要物种。
- `post_likes`、`post_favorites`：用户互动关系，均以 `(post_id, user_id)` 防止重复。
- `user_follows`：关注关系，以 `(follower_id, following_id)` 防止重复，并禁止关注自己。
- `community_events`：组织者、封面、时间、地点、GPS、容量、报名截止、状态和推荐标记。
- `event_registrations`：报名、取消、候补、签到状态，以 `(event_id, user_id)` 防止重复。

所有新表和字段均在 Alembic 迁移中提供中文数据库注释；互动总数保存在 `posts` 的缓存列中，关系表是最终事实来源。生产环境可通过定时校准任务修复极端并发下的计数偏差。

## 4. 内容状态流

### 动态

`draft → pending → published → hidden/removed`

- `published` 对用户可见，管理端显示为 `approved`。
- `hidden` 用于可恢复的审核隐藏。
- `removed` 为逻辑删除，不从数据库物理删除，便于审计。

### 评论

`pending/published → hidden/removed`

### 活动

`draft → published → finished`，任意未开始活动可进入 `cancelled`。

### 报名

`registered/waitlisted → checked_in`，用户取消进入 `cancelled`。达到人数上限后新报名自动进入候补。

## 5. API 路径

用户端统一前缀：`/api/v1/community`

- `GET /home`：社区首页聚合。
- `GET /feed?feed_type=discover|following|featured`：发现、关注或精选动态。
- `GET /topics`、`GET /events`、`GET /leaderboard`。
- `POST /posts`、`DELETE /posts/{id}`。
- `PUT /posts/{id}/like`、`PUT /posts/{id}/favorite`、`POST /posts/{id}/share`。
- `GET|POST /posts/{id}/comments`。
- `PUT /users/{id}/follow`。
- `POST /events/{id}/register`。

管理端：

- `GET /posts`、`GET /comments`。
- `PATCH /posts/{id}/moderate`、`PATCH /comments/{id}/moderate`。

## 6. 隐私和 GPS

- 动态只存储用于展示的 `location_name`，默认不公开原始经纬度。
- 精确 GPS 应继续保存在受权限保护的观察记录中；公开社区仅使用城市、保护区或模糊网格位置。
- 对濒危物种需在 API 输出前自动降低坐标精度或隐藏位置，避免暴露栖息点。
- 活动地点 GPS 属于组织方公开信息，可用于地图导航，但取消活动后应停止公开导航入口。

## 7. 跨端实现约束

- 页面使用 Vue 3 + uni-app 组件，兼容 H5、小程序和 App。
- 文案、按钮和图标均由前端渲染，横幅素材不包含烘焙文字。
- H5 在手机视口全宽显示；桌面预览固定为 440px。
- 底部相机按钮沿用全局凸起原画实现，社区页面不另建导航系统。
