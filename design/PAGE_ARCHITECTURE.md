# Page Architecture

## 固定主导航

顺序和数量禁止修改：

1. 探索 Explore
2. 图鉴 Atlas
3. AI Camera
4. 社区 Community
5. 我的 Profile

AI Camera 永远位于正中央，使用 56–64px Forest Green 圆形按钮，略高于 TabBar，但不能成为夸张 FAB。普通图标约 24px，文字 11–12px；Active 为 Forest Green，Inactive 为 Neutral Gray。

## Explore

定位为 Location-based Biodiversity Discovery，回答“我现在所在的位置，附近有哪些生命值得发现？”

固定顺序：

1. Header：Earth Atlas、可切换位置和通知
2. Today's Discovery：单个推荐物种 Hero
3. Nearby Species：4–6 个横向物种卡片
4. Nearby Ecosystems：3–5 个本地生态圈横向卡片
5. Ecosystem Exploration Progress / Achievement
6. Quick Discovery Entry（空间允许时）
7. 固定 Bottom TabBar

首屏必须看到 Today’s Discovery、Nearby Species、Nearby Ecosystems 的至少部分内容和固定 TabBar。允许短滚动，禁止长信息流和无限滚动。

### Today's Discovery

只显示一个物种，依据位置、季节、近期观察、代表性、保护意义和兴趣推荐。包含主视觉、中文名、英文通用名、科学名、必要保护状态和详情入口，不塞入百科长文。

### Nearby Species

卡片包含图片、中文名、弱化的科学名、符合数据精度的距离或区域标签，以及后期发现状态。

### Nearby Ecosystems

仅展示附近 Ecosystem，不创建独立“待发现生态圈”。卡片包含真实环境图、名称、代表物种数量、探索进度、解锁状态和可选区域标签，不堆长文。

### Ecosystem Progress

保留未接触、已发现、探索中、完成核心探索四种状态。首页轻量呈现已解锁数量、区域进度和下一里程碑；完整成就进入 Profile。禁止宝箱、金币、锁链和夸张 XP。

## Atlas

职责是主动查找全部知识，与 Explore 的系统推荐相区分。包含物种分类、全部物种、收藏、最近浏览、生态分类和搜索。搜索支持中文名、英文名、学名、分类、地点和生态圈。

## AI Camera

点击中间 Tab 后直接进入 AI Observe Camera，不经过复杂菜单。主要能力：拍摄、相册上传、退出、Flash 和辅助识别。

## Community

定位为 Citizen Science Community，而不是朋友圈。优先附近观察、物种发现、自然记录、专家内容、保护行动和社区挑战；不优先自拍、纯文字动态和无关生活内容。

## Profile

承载 Observation History、Species Collection、Ecosystem Achievement、Exploration Map、Contribution、Badges、Settings 和 Privacy。完整生态圈探索成就在此展示。
