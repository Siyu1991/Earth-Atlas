# Component Rules

## TabBar

- 固定五项且顺序不可变。
- Camera 位于中央，Forest Green 圆形按钮 56–64px。
- 普通图标约 24px，标签 11–12px。
- 白色或极浅透明背景，不使用强玻璃效果。

## Cards

- 仅包裹明确可交互的内容。
- Hero 使用 20–24px 圆角；普通卡片使用 12px 或 16px。
- 阴影使用规范 token，不自行发明层级。
- 页面分组优先考虑留白，而不是继续增加卡片。

## Species Cards

- 图片承担主要视觉。
- 中文名为一级信息。
- 学名弱化、斜体。
- 位置和距离表达必须符合数据精度。
- 首页只展示 4–6 个代表物种。

## Ecosystem Cards

- 使用真实生态环境图像。
- 只呈现名称、代表物种数量、探索进度、状态和可选区域标签。
- 首页只展示 3–5 个用户可接触的附近生态圈。

## Icons

- 所有图标使用同一 Monoline SVG 系统。
- `stroke-linecap="round"`、`stroke-linejoin="round"`。
- 视觉线宽 1.8–2.2px。
- 禁止用 Unicode 符号或 Emoji 作为正式产品图标。

## Motion

- 默认 240ms ease-out。
- 只对状态变化、层级切换和空间关系提供反馈。
- 支持 reduced-motion 降级。
