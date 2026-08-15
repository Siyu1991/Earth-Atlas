# Earth Atlas UI Design Specification v1.0

## 1. 产品定位

- 产品：Earth Atlas
- 中文语义：地球生命图鉴 / 全球生物多样性智能探索平台
- 核心价值：Discover Life / Understand Nature / Connect Ecosystems
- 产品通过物种、地理位置、生态系统、观察记录和生态关系，帮助用户理解当前位置周围真实存在的生命世界。
- 它不是普通动物百科，也不是单纯的 AI 拍照识别工具。

## 2. 品牌视觉语言

整体气质：Premium Natural History、Scientific Editorial、Minimalist、Nature Intelligence、Modern Museum。

参考 Apple 的克制与产品感、National Geographic 的自然观察与科学感、自然历史博物馆的可信度，以及高端自然历史图鉴的收藏感。

严禁变成儿童科普、卡通、游戏、赛博朋克 AI、旅游、电商、普通社交、传统后台或通用 Material Design 模板。

## 3. 核心设计原则

### 自然是主角

图片、物种和生态环境承担主要视觉表达，UI 退后。不得用装饰边框、复杂渐变、炫光或高饱和色抢夺注意力。

### 信息层级明确

- 每个区域只有一个主要目的。
- 不把多个功能堆入同一张卡片。
- 一级内容明显大于二级信息。
- 辅助说明采用低对比度。

### 留白与秩序

利用留白建立呼吸感、高级感、视觉节奏和科学出版物秩序，但不能让核心内容过小。

### 少即是多

首页不是信息流、门户或 Dashboard，只优先呈现当前位置、今日发现、附近物种、附近生态圈与核心探索入口。

## 4. 色彩

- Forest Green `#2E7D32`：CTA、选中、TabBar Active、进度、完成状态和少量品牌强调；禁止大面积铺满页面。
- Deep Forest `#174D32`：高级标题、深色品牌文字、重点科学信息。
- Primary Background `#FFFFFF`
- Secondary Background `#F7F9F6`
- Card `rgba(255,255,255,0.94)`
- Primary Text `#17221C`
- Secondary Text `#647069`
- Tertiary Text `#9AA39E`
- Divider `#E8ECE8`

生态环境只允许低饱和自然色：Earth Green、Moss Green、Ocean Blue、Sand Beige、Wetland Teal。

## 5. 字体

- 首选 SF Pro Display / SF Pro Text；中文使用系统原生字体。
- Hero 物种名：28–34px
- 页面标题：24–28px
- 区域标题：18–20px
- 卡片标题：15–17px
- 正文：14–16px
- 辅助文字：11–13px
- 学名：13–16px，Italic
- 不大面积使用粗重黑体，不全大写，标题保留充足行高和间距。

## 6. 圆角、阴影与网格

- 圆角：8 / 12 / 16 / 20–24 / 999px
- 普通阴影：`0 4px 16px rgba(20,40,30,0.06)`
- 大型悬浮：`0 8px 30px rgba(20,40,30,0.08)`
- 移动水平边距：16–20px，推荐 20px
- Section Gap：20–28px
- Card Gap：10–14px
- 禁止深黑阴影、拟物高光、Neumorphism 和随意间距。

## 7. 图标

统一 Monoline 图标：圆角端点、圆角连接、1.8–2.2px 线宽与一致视觉重量。

禁止 Emoji、Clip Art、3D Icon、儿童图标以及不同图标体系混用。

一级分类固定为动物、植物、真菌、昆虫、海洋生物。采用科学轮廓：动物足迹或轮廓、植物标本叶片、菌盖与菌柄、蜻蜓或昆虫轮廓、鱼类或海洋生物侧面轮廓。

## 8. 图像体系

### Hero / UI Species Assets

用于首页、卡片和 UI 主视觉。采用主体明确、风格高度统一、能与 UI 组合的博物馆级自然历史插画。

### Species Editorial Collection

用于物种详情、公众号和未来图书。采用 Museum-grade Natural History Editorial Artwork、真实栖息地与科学出版物风格，不呈现 AI 海报感。

两套体系不可混用，不随意使用风格不一致的图库图片。

## 9. 数据真实性

- “附近”必须匹配数据精度。
- 区域分布数据不得伪装成某个个体的实时 GPS 距离。
- 附近生态圈必须是用户实际可接触的本地生态系统，不推荐无关地域生态圈。
- 生态空间层级固定为 Earth → Region → Ecosystem → Microhabitat。

## 10. 卡片与动效

- 不把所有内容套入白色卡片；允许图像直入页面、文字直接排版和留白分组。
- 卡片仅用于明确的交互区域。
- 动效保持 Subtle / Natural / Calm，时长 200–350ms，Ease Out。
- 允许淡入、物种切换、进度动画、地球缓慢旋转和节点轻微呼吸。
- 禁止大幅 Bounce、强烈缩放、粒子、闪光和游戏式跳动。

## 11. MVP 约束

当前优先保证 Explore、Atlas、AI Camera、Species Detail 和 Profile 基础能力；Community 先做轻量版本。不得把所有未来功能提前塞入首页。

## 12. 强制禁止项

- 不重设计品牌或引入新的视觉风格。
- 不改变五栏导航。
- 不增加无关功能或长滚动 Dashboard。
- 不使用 Emoji、彩色通用分类图标或营销海报布局。
- 不把移动页面做成桌面 Dashboard。
- 不让所有 Section 都成为卡片。
- 不滥用渐变、玻璃效果和游戏化表现。
