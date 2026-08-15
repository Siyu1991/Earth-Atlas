# Earth Atlas 技术栈

## 架构目标

Earth Atlas 采用 Vue 3 为统一前端技术栈。用户端使用一套跨端代码，同时输出 H5、微信小程序和后续 iOS/Android App；管理后台独立部署，但继续使用 Vue 3，共享接口契约和设计变量。

## 用户端

- 框架：Vue 3 Composition API
- 跨端框架：uni-app
- 构建工具：Vite 5
- 状态管理：Vue Composition API；业务规模需要集中状态时再引入与编译器兼容的 Pinia
- 样式：SCSS + 统一设计变量
- 首发平台：微信小程序
- 同步输出：H5
- 后续平台：iOS、Android App
- H5 开发地址：`http://localhost:5173/`
- 小程序产物：`dist/build/mp-weixin`

当前 uni-app CLI 的 H5 Vue 运行时存在一个 slot 只读属性兼容问题。项目的 `postinstall` 会执行 `scripts/patch-uni-h5.mjs`，应用兼容修正；升级 uni-app 后必须重新审核该补丁。

### 跨端原则

- 页面、业务状态、API 客户端和表单校验尽量共用。
- 相机、定位、文件、通知等能力通过 `uni.*` API 调用。
- 平台独有能力通过 uni-app 条件编译隔离。
- H5 可使用的 DOM 或 Three.js 能力不能直接假设小程序可用；需要提供 Canvas、地图组件或静态降级版本。
- 响应式 H5 延续 `localhost:5173` 原型的自然图鉴视觉语言，但页面布局使用流式尺寸，不再固定为 `393 × 852`。

### 地图能力

- 页面统一使用 `MapCanvas` 与 `src/services/map`，禁止直接依赖厂商全局对象。
- H5：百度地图 JavaScript API GL；无浏览器端 AK 时自动使用静态降级地图。
- 微信小程序：uni-app 原生 `<map>` 负责底图，百度小程序 JavaScript API 负责 POI、地址解析等数据能力。
- App：uni-app Maps 原生模块接入百度 Android/iOS SDK；AK 通过 `manifest.json` 原生配置管理。
- 后端业务坐标统一为 WGS84，uni-app 地图使用 GCJ-02，百度 H5 使用 BD-09。
- 接入清单及 AK 配置见 `docs/BAIDU_MAP_INTEGRATION.md`。

## 管理后台

- 框架：Vue 3
- 路由：Vue Router 4
- 构建工具：Vite
- 功能范围：物种资料、图片质量、识别任务、人工审核、观察记录、用户、社区、任务、成就和系统设置。
- 本地开发地址：`http://localhost:3000/`

管理后台不与用户端共用页面，因为桌面管理任务的信息密度和权限模型不同；两端共享类型、枚举、API OpenAPI 契约和品牌设计变量。

## 服务端

- Web 框架：FastAPI
- ORM：SQLAlchemy 2
- 数据迁移：Alembic
- 数据库：MySQL（PyMySQL）
- 缓存和异步状态：Redis
- 鉴权：JWT
- 静态物种图片：FastAPI StaticFiles / 后续对象存储与 CDN
- API 前缀：`/api/v1`
- 本地开发地址：`http://localhost:8000/`
- 接口文档：`http://localhost:8000/docs`

## 物种识别

### 小程序首发阶段

1. 小程序负责拍照、相册选择、压缩、主体引导和基础质量提示。
2. 图片上传服务端。
3. 服务端完成主体检测、裁剪、物种候选识别与地理分布重排。
4. 客户端展示 Top-K 候选，用户确认后创建观察记录。
5. 中低置信度结果进入管理后台人工审核。

### App 阶段

- 增加可下载的轻量量化模型包，用于离线图片质量检测、主体检测和常见物种初筛。
- 高置信度常见物种允许离线返回候选。
- 近缘种、多主体、长尾物种和低置信度结果回退服务端。
- 服务端保留更大的生物视觉模型，并结合时间、位置和物种分布信息重排。

## 项目目录

```text
earth-atlas/
├─ src/                    # Vue 3 + uni-app 用户端（H5/小程序/App）
│  ├─ pages/               # 跨端页面
│  ├─ components/          # 跨端组件
│  ├─ styles/              # 设计变量
│  ├─ pages.json           # 页面与 TabBar
│  └─ manifest.json        # 平台配置
├─ admin/                  # Vue 3 管理后台
├─ backend/                # FastAPI 服务端
├─ design/                 # 前端视觉规范、页面规则与设计变量
├─ frontend/               # 旧 Taro React 实现，仅迁移参考，停止新增功能
└─ docs/TECH_STACK.md      # 本文档
```

## 常用命令

在 `earth-atlas` 目录执行：

```bash
npm run dev:h5
npm run build:h5
npm run dev:mp-weixin
npm run build:mp-weixin
npm run build:app
```

管理后台在 `earth-atlas/admin` 目录执行：

```bash
npm run dev
npm run build
```

后端在 `earth-atlas/backend` 目录执行：

```bash
.venv/Scripts/python -m uvicorn app.main:app --reload --port 8000
```

## 迁移状态

- `src` 是新的正式用户端。
- `frontend` 旧 Taro React 项目已经停止继续开发，暂时保留用于核对旧页面和业务字段。
- 所有新用户端页面必须使用 Vue 3 编写。
- 旧页面全部迁移并完成小程序验证后，再单独清理 legacy 目录。
