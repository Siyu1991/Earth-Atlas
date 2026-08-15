<template>
  <view class="map-page">
    <MapCanvas ref="mapCanvas" class="full-map" :center="center" :markers="markers" :radius-meters="radiusMeters" :zoom="mapLevel" :map-type="mapType" @marker-tap="showLocationName">
      <image class="fallback-image" :src="fallbackMap" mode="aspectFill" />
      <view class="fallback-wash" />
      <view class="fallback-radius" :style="{ width: `${radiusSize}rpx`, height: `${radiusSize}rpx` }" />
      <view class="fallback-pin"><i /><b /></view>
    </MapCanvas>

    <view class="map-header safe-top">
      <button class="round-button back-button" aria-label="返回" @tap="goBack"><i /></button>
      <view><text>观察位置</text><text>{{ locationName }}</text></view>
      <button class="round-button" aria-label="地图类型" @tap="toggleMapType"><i class="layer-icon"><b /></i></button>
    </view>

    <view class="privacy-card">
      <view><i>✓</i><view><text>已保护观察位置</text><text>地图仅展示约 {{ displayRadius }} 的模糊范围</text></view></view>
      <button @tap="showPrivacy">为什么？</button>
    </view>

    <view class="map-actions safe-bottom">
      <button @tap="recenter"><i class="target-icon"><b /></i><text>回到观察点</text></button>
    </view>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import MapCanvas from '../../components/MapCanvas.vue'
import { COORDINATE_SYSTEM, mapService } from '../../services/map'
import fallbackMap from '../../assets/community/nearby/dalian-coast-map.webp'

const mapCanvas = ref(null)
const center = ref(mapService.createPoint(39.02, 121.73, COORDINATE_SYSTEM.WGS84))
const radiusMeters = ref(1000)
const locationName = ref('模糊观察位置')
const mapType = ref('normal')
const mapLevel = computed(() => radiusMeters.value <= 500 ? 15 : radiusMeters.value <= 1500 ? 14 : 12)
const radiusSize = computed(() => Math.max(190, Math.min(420, 360000 / Math.max(radiusMeters.value, 500))))
const displayRadius = computed(() => radiusMeters.value >= 1000 ? `${Number((radiusMeters.value / 1000).toFixed(1))} km` : `${radiusMeters.value} m`)
const markers = computed(() => [{ id: 'observation-location', title: locationName.value, point: center.value }])

onLoad(options => {
  const latitude = Number(options?.lat)
  const longitude = Number(options?.lng)
  const radius = Number(options?.radius)
  if (Number.isFinite(latitude) && Number.isFinite(longitude)) center.value = mapService.createPoint(latitude, longitude, COORDINATE_SYSTEM.WGS84)
  if (Number.isFinite(radius) && radius > 0) radiusMeters.value = radius
  if (options?.name) locationName.value = decodeURIComponent(options.name)
})

function goBack() { uni.navigateBack({ delta: 1, fail: () => uni.switchTab({ url: '/pages/community/index' }) }) }
function recenter() { mapCanvas.value?.recenter() }
function toggleMapType() { mapType.value = mapType.value === 'normal' ? 'satellite' : 'normal' }
function showLocationName() { uni.showToast({ title: locationName.value, icon: 'none' }) }
function showPrivacy() { uni.showModal({ title: '位置隐私保护', content: '公开页面使用模糊后的坐标。濒危或易受干扰物种会使用更大的模糊半径，精确坐标只在受控业务中使用。', showCancel: false }) }
</script>

<style lang="scss" scoped>
.map-page{position:relative;min-height:100vh;overflow:hidden;color:#172119;background:#dfe8df}.map-page button{margin:0!important;padding:0;border:0;background:transparent;line-height:normal}.map-page button:after{display:none!important}.full-map{position:absolute!important;inset:0}.fallback-image,.fallback-wash{position:absolute;inset:0;width:100%;height:100%}.fallback-wash{background:rgba(226,239,224,.08)}.fallback-radius{position:absolute;left:50%;top:49%;transform:translate(-50%,-50%);border:2rpx solid rgba(54,120,69,.58);border-radius:50%;background:rgba(76,132,84,.12)}.fallback-pin{position:absolute;left:50%;top:49%;width:52rpx;height:62rpx;transform:translate(-50%,-50%);filter:drop-shadow(0 7rpx 8rpx rgba(27,61,34,.24))}.fallback-pin:after{content:'';position:absolute;left:8rpx;bottom:0;width:35rpx;height:35rpx;transform:rotate(45deg);border-radius:50% 50% 50% 3rpx;background:#fff}.fallback-pin i{position:absolute;z-index:2;left:6rpx;top:0;width:39rpx;height:39rpx;border:5rpx solid #fff;border-radius:50%;background:#3e884b}.fallback-pin b{position:absolute;z-index:3;left:21rpx;top:15rpx;width:10rpx;height:10rpx;border-radius:50%;background:#fff}.map-header{position:absolute;z-index:10;left:20rpx;right:20rpx;top:0;min-height:112rpx;padding-top:env(safe-area-inset-top);display:grid;grid-template-columns:58rpx 1fr 58rpx;align-items:center;gap:16rpx}.map-header>view{text-align:center}.map-header>view text{display:block}.map-header>view text:first-child{font-family:Georgia,'Songti SC',serif;font-size:26rpx;font-weight:700}.map-header>view text:last-child{max-width:440rpx;margin:5rpx auto 0;overflow:hidden;color:#59645c;font-size:14rpx;text-overflow:ellipsis;white-space:nowrap}.round-button{width:54rpx;height:54rpx;display:flex!important;align-items:center;justify-content:center;border:1rpx solid rgba(38,62,44,.08)!important;border-radius:50%!important;background:rgba(255,255,255,.94)!important;box-shadow:0 6rpx 18rpx rgba(25,49,31,.12)!important}.back-button i{width:15rpx;height:15rpx;transform:rotate(45deg);border-left:3rpx solid #172119;border-bottom:3rpx solid #172119}.layer-icon{position:relative;width:24rpx;height:16rpx;transform:rotate(30deg);border:2rpx solid currentColor}.layer-icon:before,.layer-icon b{content:'';position:absolute;left:-2rpx;width:24rpx;height:16rpx;border:2rpx solid currentColor}.layer-icon:before{top:5rpx}.layer-icon b{top:10rpx}.privacy-card{position:absolute;z-index:10;left:24rpx;right:24rpx;bottom:calc(92rpx + env(safe-area-inset-bottom));min-height:82rpx;padding:14rpx 16rpx;display:flex;align-items:center;justify-content:space-between;border:1rpx solid rgba(41,67,48,.07);border-radius:19rpx;background:rgba(255,255,255,.95);box-shadow:0 8rpx 25rpx rgba(25,48,31,.1);backdrop-filter:blur(12rpx)}.privacy-card>view{display:flex;align-items:center}.privacy-card>view>i{width:35rpx;height:35rpx;display:flex;align-items:center;justify-content:center;border-radius:50%;color:#fff;background:#477b50;font-size:17rpx;font-style:normal}.privacy-card>view>view{margin-left:12rpx}.privacy-card text{display:block}.privacy-card text:first-child{font-size:17rpx;font-weight:700}.privacy-card text:last-child{margin-top:5rpx;color:#707a72;font-size:13rpx}.privacy-card>button{color:#3e7448;font-size:14rpx}.map-actions{position:absolute;z-index:10;left:0;right:0;bottom:0;height:calc(72rpx + env(safe-area-inset-bottom));padding-bottom:env(safe-area-inset-bottom);display:flex;align-items:center;justify-content:center;background:rgba(255,255,255,.98);box-shadow:0 -7rpx 22rpx rgba(25,48,31,.08)}.map-actions button{height:54rpx;padding:0 25rpx!important;display:flex!important;align-items:center;gap:11rpx;border-radius:28rpx!important;color:#fff;background:#397748!important;font-size:17rpx}.target-icon{position:relative;width:21rpx;height:21rpx;border:2rpx solid currentColor;border-radius:50%}.target-icon:before,.target-icon:after{content:'';position:absolute;background:currentColor}.target-icon:before{left:8rpx;top:-6rpx;width:2rpx;height:30rpx}.target-icon:after{left:-6rpx;top:8rpx;width:30rpx;height:2rpx}.target-icon b{position:absolute;left:6rpx;top:6rpx;width:6rpx;height:6rpx;border-radius:50%;background:currentColor}
/* #ifdef H5 */
@media(min-width:700px){.map-page{width:440px;margin:0 auto}}
/* #endif */
</style>
