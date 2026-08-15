# Earth Atlas 百度地图接入说明

## 1. 当前抽象边界

页面不得直接调用 `BMapGL`、`uni.getLocation`、`uni.chooseLocation` 或自行处理坐标系。统一使用：

- `src/components/MapCanvas.vue`：地图渲染、标记、搜索半径和渲染器降级。
- `src/services/map/index.js`：定位、选点、打开外部位置、距离和隐私坐标。
- `src/services/map/coordinates.js`：WGS84、GCJ-02、BD-09 转换。
- `src/services/map/baidu-h5.js`：H5 百度 JSAPI GL 的懒加载和覆盖物创建。
- `src/services/map/config.js`：按 H5、微信小程序、App 选择运行时。

业务数据库和后端 API 统一保存、接收 WGS84；uni-app 原生地图使用 GCJ-02；百度 H5 地图使用 BD-09。转换只能发生在地图服务层。

## 2. 已纳入地图抽象的页面

| 页面 | 地图用途 | 当前路由 |
| --- | --- | --- |
| 附近观察 | 当前定位、搜索半径、物种标记、卫星图切换 | `/pages/community/nearby` |
| 观察动态详情 | 模糊观察位置预览 | `/pages/community/post?id={id}` |
| 统一地图页 | 展开模糊位置、回到观察点、位置隐私说明 | `/pages/map/index` |

Atlas 的 3D 地球属于生命网络可视化，不接入二维百度地图 SDK。

## 3. 需要申请的密钥

百度地图不同端不能共用同一个 AK：

1. H5：创建“浏览器端”应用，获得 H5 AK；Referer 白名单至少加入 `localhost:*`、测试域名和正式域名。
2. 微信小程序：创建“微信小程序”应用，填写真实微信 AppID，获得小程序 AK。
3. Android App：创建 Android 应用，准备正式包名和签名 SHA1，获得 Android AK。
4. iOS App：创建 iOS 应用，准备正式 Bundle ID，获得 iOS AK。

注意：微信小程序的底图和定位由微信地图能力提供。百度微信小程序 JavaScript API 用于 POI、地址解析、天气等数据服务，不能把微信底图替换成百度底图。

## 4. AK 配置位置

复制根目录 `.env.example` 为 `.env.local`：

```dotenv
VITE_MAP_PROVIDER=baidu
VITE_BAIDU_MAP_H5_AK=浏览器端AK
VITE_BAIDU_MAP_H5_STYLE_ID=
VITE_BAIDU_MAP_MP_AK=微信小程序AK
VITE_BAIDU_MAP_APP_ENABLED=false
```

App 原生 AK 不应写入前端环境变量。拿到 AK 后，在 `src/manifest.json` 的 `app-plus.distribute.sdkConfigs.maps.baidu` 中配置：

```json
{
  "appkey_android": "Android AK",
  "appkey_ios": "iOS AK"
}
```

完成 App 原生 SDK 配置并制作自定义基座后，再把 `VITE_BAIDU_MAP_APP_ENABLED` 改为 `true`。

## 5. 微信小程序后续接入

- 将百度官方 `bmap-wx.min.js` 放到 `src/vendor/baidu-map/`，由单独的百度数据服务适配器导入。
- 在微信公众平台配置百度 API 所需的 request 合法域名。
- `MapCanvas` 继续使用 uni-app `<map>` 渲染，百度适配器只负责 POI、逆地址解析、天气等能力。
- `src/manifest.json` 的 `mp-weixin.appid` 填写正式小程序 AppID。

## 6. 位置隐私

- 普通公开观察点在服务端输出前进行网格模糊，默认约 1 km。
- 濒危、繁殖地或易受干扰物种使用更大的模糊范围，或不输出地图点。
- `MapCanvas` 只接收公开坐标，不应接触数据库中的原始敏感坐标。
- 前端 `obscurePoint` 只能用于预览和防误用，不能替代服务端隐私处理。

## 7. 无密钥降级

H5 未配置 AK、SDK 网络失败或 App 原生地图未启用时，`MapCanvas` 自动显示页面提供的静态设计，不阻塞附近观察、详情和筛选功能。配置正确后无需修改页面代码，渲染器会自动切换。
