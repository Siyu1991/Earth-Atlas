<template>
  <view class="earth-map-canvas">
    <!-- #ifdef H5 -->
    <view v-if="activeRenderer === 'baidu-h5'" :id="mapId" class="provider-map" />
    <view v-else class="map-fallback"><slot /></view>
    <!-- #endif -->

    <!-- #ifndef H5 -->
    <map
      v-if="activeRenderer === 'uni-native'"
      :id="mapId"
      class="provider-map"
      :latitude="nativeCenter.latitude"
      :longitude="nativeCenter.longitude"
      :scale="zoom"
      :markers="nativeMarkers"
      :circles="nativeCircles"
      :show-location="showLocation"
      :enable-poi="showPoi"
      :enable-traffic="showTraffic"
      @markertap="handleNativeMarkerTap"
      @regionchange="$emit('region-change', $event)"
      @error="handleError"
    />
    <view v-else class="map-fallback"><slot /></view>
    <!-- #endif -->

    <view v-if="loading" class="map-loading"><view class="loading-dot" /><text>地图加载中</text></view>
  </view>
</template>

<script setup>
import { computed, getCurrentInstance, onBeforeUnmount, onMounted, ref, watch } from 'vue'
import { createBaiduH5Map, updateBaiduH5Map } from '../services/map/baidu-h5'
import { COORDINATE_SYSTEM, mapService } from '../services/map'

const props = defineProps({
  center: { type: Object, required: true },
  markers: { type: Array, default: () => [] },
  radiusMeters: { type: Number, default: 0 },
  zoom: { type: Number, default: 14 },
  mapType: { type: String, default: 'normal' },
  interactive: { type: Boolean, default: true },
  showLocation: { type: Boolean, default: true },
  showPoi: { type: Boolean, default: false },
  showTraffic: { type: Boolean, default: false },
})

const emit = defineEmits(['marker-tap', 'ready', 'error', 'region-change'])
const instance = getCurrentInstance()
const mapId = `earth-map-${instance?.uid || Date.now()}`
const configuredRenderer = mapService.renderer()
const failed = ref(false)
const loading = ref(configuredRenderer === 'baidu-h5')
const activeRenderer = computed(() => failed.value ? 'fallback' : configuredRenderer)
const nativeMarkerLookup = new Map()
let baiduMap = null
let refreshTimer = null

const normalizedCenter = computed(() => mapService.createPoint(
  props.center.latitude,
  props.center.longitude,
  props.center.coordinateSystem || COORDINATE_SYSTEM.WGS84,
))
const nativeCenter = computed(() => mapService.convertPoint(normalizedCenter.value, COORDINATE_SYSTEM.GCJ02))
const nativeMarkers = computed(() => {
  nativeMarkerLookup.clear()
  return props.markers.map((item, index) => {
    const point = mapService.convertPoint(item.point, COORDINATE_SYSTEM.GCJ02)
    const markerId = index + 1
    nativeMarkerLookup.set(markerId, item)
    return {
      id: markerId,
      latitude: point.latitude,
      longitude: point.longitude,
      iconPath: item.iconPath || item.image || '',
      width: item.width || 44,
      height: item.height || 44,
      rotate: item.rotate || 0,
      alpha: item.alpha ?? 1,
      callout: item.callout,
    }
  })
})
const nativeCircles = computed(() => props.radiusMeters > 0 ? [{
  ...nativeCenter.value,
  radius: props.radiusMeters,
  color: '#397748A6',
  fillColor: '#6F9C7221',
  strokeWidth: 1,
}] : [])

async function initializeH5Map() {
  if (activeRenderer.value !== 'baidu-h5') return
  loading.value = true
  try {
    baiduMap = await createBaiduH5Map({
      elementId: mapId,
      center: normalizedCenter.value,
      zoom: props.zoom,
      markers: props.markers,
      radiusMeters: props.radiusMeters,
      mapType: props.mapType,
      onMarkerTap: marker => emit('marker-tap', marker),
    })
    if (!props.interactive) {
      baiduMap.disableDragging()
      baiduMap.disableScrollWheelZoom()
      baiduMap.disableDoubleClickZoom()
    }
    emit('ready', { renderer: activeRenderer.value, map: baiduMap })
  } catch (error) {
    failed.value = true
    emit('error', error)
  } finally {
    loading.value = false
  }
}

function scheduleH5Refresh() {
  if (activeRenderer.value !== 'baidu-h5') return
  clearTimeout(refreshTimer)
  refreshTimer = setTimeout(initializeH5Map, 80)
}

function handleNativeMarkerTap(event) {
  const item = nativeMarkerLookup.get(Number(event.detail?.markerId))
  if (item) emit('marker-tap', item)
}

function handleError(error) {
  failed.value = true
  emit('error', error)
}

function recenter() {
  if (baiduMap) updateBaiduH5Map(baiduMap, normalizedCenter.value, props.zoom)
  // #ifndef H5
  if (activeRenderer.value === 'uni-native') uni.createMapContext(mapId, instance?.proxy).moveToLocation()
  // #endif
}

onMounted(initializeH5Map)
watch(() => [props.center, props.markers, props.radiusMeters, props.mapType], scheduleH5Refresh, { deep: true })
onBeforeUnmount(() => clearTimeout(refreshTimer))
defineExpose({ recenter, renderer: activeRenderer })
</script>

<style scoped>
.earth-map-canvas{position:relative;width:100%;height:100%;overflow:hidden}.provider-map,.map-fallback{position:absolute;inset:0;width:100%;height:100%}.map-fallback{background:#dfeae0}.map-loading{position:absolute;z-index:20;left:50%;top:50%;padding:8rpx 14rpx;transform:translate(-50%,-50%);display:flex;align-items:center;gap:9rpx;border-radius:18rpx;color:#405447;background:rgba(255,255,255,.9);font-size:14rpx;box-shadow:0 6rpx 16rpx rgba(25,47,31,.1)}.loading-dot{width:8rpx;height:8rpx;border-radius:50%;background:#397748;animation:pulse 1s ease-in-out infinite}@keyframes pulse{50%{opacity:.35;transform:scale(.75)}}
</style>
