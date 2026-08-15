<template>
  <view class="nearby-page">
    <view class="nearby-header safe-top">
      <button class="header-circle back-button" aria-label="返回社区" @tap="goBack"><i /></button>
      <view class="header-copy">
        <text>附近观察</text>
        <button @tap="chooseLocation"><i class="tiny-pin" />大连市 · <b>辽东湾海岸</b><i class="down-arrow" /></button>
      </view>
      <view class="header-actions">
        <button class="header-circle" aria-label="搜索附近观察" @tap="searchOpen = true"><i class="search-icon" /></button>
        <button class="header-circle" aria-label="筛选附近观察" @tap="filterOpen = true"><i class="funnel-icon" /></button>
        <button class="header-circle more-button" aria-label="更多操作" @tap="openMore"><i /><i /><i /></button>
      </view>
    </view>

    <scroll-view class="category-scroll" scroll-x :show-scrollbar="false">
      <view class="category-track">
        <button v-for="category in categories" :key="category.key" :class="['category-chip', { active: selectedCategory === category.key }]" @tap="selectCategory(category.key)">
          <text class="category-symbol">{{ category.symbol }}</text><text>{{ category.label }}</text>
        </button>
        <button class="category-chip" @tap="showMoreCategories"><text class="category-symbol plus-symbol">+</text><text>更多</text><i class="down-arrow" /></button>
      </view>
    </scroll-view>

    <MapCanvas
      ref="mapCanvas"
      class="map-panel"
      :center="currentLocation"
      :markers="mapMarkers"
      :radius-meters="radiusKm * 1000"
      :zoom="mapLevel"
      :map-type="mapType"
      @marker-tap="focusMapMarker"
    >
      <image class="map-background" :src="mapBackground" mode="aspectFill" />
      <view class="map-wash" />
      <text class="map-label mountain-label">北大山<br />石槽风景区</text>
      <text class="map-label bay-label">辽东湾</text>
      <text class="map-label park-label">召盘风景区</text>
      <view class="radius-circle" :style="{ transform: `translate(-50%, -50%) scale(${mapZoom})` }" />
      <view class="range-line"><i /><text>{{ radiusKm }} km</text></view>
      <button class="current-pin" aria-label="当前位置" @tap="recenter"><i /><b /></button>

      <button v-for="record in mapRecords" :key="record.id" :class="['cluster-marker', { selected: selectedId === record.id }]" :style="record.marker" :aria-label="`${record.name}附近观察`" @tap="focusRecord(record)">
        <image :src="record.image" mode="aspectFill" /><text>{{ record.clusterCount }}</text>
      </button>
      <i v-for="dot in mapDots" :key="dot.left + dot.top" class="map-dot" :style="dot" />

      <view class="map-controls">
        <button aria-label="回到当前位置" @tap="recenter"><i class="target-icon"><b /></i></button>
        <button aria-label="切换地图图层" @tap="toggleLayer"><i class="layer-icon"><b /><em /></i></button>
      </view>
    </MapCanvas>

    <view class="records-sheet">
      <view class="sheet-handle" />
      <view class="records-heading">
        <view><view><text>附近观察</text><i class="info-icon">i</i></view><text>共 {{ totalCount }} 条记录</text></view>
        <button @tap="toggleSort">{{ sortMode === 'recent' ? '最近' : '距离' }}<i class="down-arrow" /></button>
      </view>

      <view v-if="visibleRecords.length" class="record-list">
        <button v-for="record in visibleRecords" :id="`nearby-${record.id}`" :key="record.id" :class="['record-row', { selected: selectedId === record.id }]" @tap="openObservation(record)">
          <image class="record-photo" :src="record.image" mode="aspectFill" />
          <view class="record-copy">
            <view class="record-name"><text>{{ record.name }}</text><i v-if="record.verified" class="verified-icon">✓</i></view>
            <text class="scientific-name">{{ record.scientificName }}</text>
            <view class="record-meta"><i class="row-pin"><b /></i><text>{{ record.location }}</text></view>
            <view class="record-meta observer-meta"><text>{{ record.observer }}</text><i class="mini-location" /><text>{{ record.time }}</text></view>
          </view>
          <view class="record-side"><text>{{ record.distance.toFixed(1) }} km</text><text>{{ record.relativeTime }}</text><image :src="record.avatar" mode="aspectFill" /></view>
        </button>
      </view>
      <view v-else class="empty-state"><text>这个范围内暂时没有{{ selectedCategoryLabel }}记录</text><text>可以扩大搜索半径，或记录你看到的物种</text><button @tap="recordObservation">记录观察</button></view>
    </view>

    <view class="nearby-actions">
      <button @tap="recordObservation"><i class="camera-icon"><b /></i><text>记录观察</text></button>
      <button class="primary-location" aria-label="定位到当前位置" @tap="recenter"><i class="location-pin"><b /></i></button>
      <button @tap="recenter"><i class="target-icon"><b /></i><text>我的位置</text></button>
    </view>

    <view v-if="searchOpen" class="overlay" @tap="searchOpen = false">
      <view class="search-sheet" @tap.stop>
        <view class="sheet-handle" />
        <view class="search-box"><i class="search-icon" /><input v-model="searchQuery" focus placeholder="搜索物种、地点或观察者" confirm-type="search" /><button @tap="searchOpen = false">完成</button></view>
        <view class="search-summary"><text>搜索范围</text><text>当前位置周边 {{ radiusKm }} km，共 {{ visibleRecords.length }} 条匹配记录</text></view>
      </view>
    </view>

    <view v-if="filterOpen" class="overlay" @tap="filterOpen = false">
      <view class="filter-sheet" @tap.stop>
        <view class="sheet-handle" />
        <view class="filter-title"><text>筛选附近观察</text><button @tap="resetFilters">重置</button></view>
        <text class="filter-label">搜索半径</text>
        <view class="radius-options"><button v-for="radius in [1, 3, 5, 10]" :key="radius" :class="{ active: radiusKm === radius }" @tap="setRadius(radius)">{{ radius }} km</button></view>
        <label class="verified-filter"><text>只看已确认物种</text><switch :checked="verifiedOnly" color="#2E7D32" @change="verifiedOnly = $event.detail.value" /></label>
        <button class="apply-filter" @tap="filterOpen = false">查看 {{ visibleRecords.length }} 条记录</button>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { observationsApi } from '../../api/observations'
import MapCanvas from '../../components/MapCanvas.vue'
import { COORDINATE_SYSTEM, mapService } from '../../services/map'
import mapBackground from '../../assets/community/nearby/dalian-coast-map.webp'

const categories = [
  { key: 'all', label: '全部', symbol: '✿' },
  { key: 'animal', label: '动物', symbol: '♧' },
  { key: 'plant', label: '植物', symbol: '⌁' },
  { key: 'bird', label: '鸟类', symbol: '◔' },
  { key: 'insect', label: '昆虫', symbol: '※' },
]

const selectedCategory = ref('all')
const selectedId = ref('')
const sortMode = ref('recent')
const searchOpen = ref(false)
const filterOpen = ref(false)
const searchQuery = ref('')
const radiusKm = ref(1)
const verifiedOnly = ref(false)
const mapZoom = ref(1)
const mapCanvas = ref(null)
const mapType = ref('normal')
const currentLocation = ref(mapService.createPoint(39.02, 121.73, COORDINATE_SYSTEM.WGS84))

const records = ref([])

const mapDots = [
  { left: '10%', top: '27%' }, { left: '23%', top: '34%' }, { left: '28%', top: '48%' },
  { left: '48%', top: '57%' }, { left: '56%', top: '8%' }, { left: '64%', top: '34%' }, { left: '75%', top: '58%' },
]

const visibleRecords = computed(() => {
  const query = searchQuery.value.trim().toLowerCase()
  let items = records.value.filter(item => selectedCategory.value === 'all' || item.category === selectedCategory.value)
  if (verifiedOnly.value) items = items.filter(item => item.verified)
  if (query) items = items.filter(item => [item.name, item.scientificName, item.location, item.observer].join(' ').toLowerCase().includes(query))
  return [...items].sort((a, b) => sortMode.value === 'distance' ? a.distance - b.distance : records.value.indexOf(a) - records.value.indexOf(b))
})

const mapRecords = computed(() => visibleRecords.value.slice(0, 5))
const mapMarkers = computed(() => mapRecords.value.map(record => ({
  id: record.id,
  title: record.name,
  image: record.image,
  point: mapService.createPoint(record.latitude, record.longitude, COORDINATE_SYSTEM.WGS84),
})))
const mapLevel = computed(() => radiusKm.value <= 1 ? 14 : radiusKm.value <= 3 ? 13 : radiusKm.value <= 5 ? 12 : 11)
const totalCount = computed(() => visibleRecords.value.length)
const selectedCategoryLabel = computed(() => categories.find(item => item.key === selectedCategory.value)?.label || '相关')

onLoad(() => locate(false))

function selectCategory(key) { selectedCategory.value = key; selectedId.value = visibleRecords.value[0]?.id || '' }
function toggleSort() { sortMode.value = sortMode.value === 'recent' ? 'distance' : 'recent' }
function setRadius(radius) { radiusKm.value = radius; mapZoom.value = Math.min(1.38, .84 + radius * .055); loadNearby() }
function resetFilters() { radiusKm.value = 1; verifiedOnly.value = false; selectedCategory.value = 'all'; searchQuery.value = '' }

function focusRecord(record) {
  selectedId.value = record.id
  uni.pageScrollTo({ selector: `#nearby-${record.id}`, duration: 280 })
}

function openObservation(record) {
  if (record.postId) uni.navigateTo({ url: `/pages/community/post?id=${encodeURIComponent(record.postId)}` })
  else uni.navigateTo({ url: `/pages/community/profile?id=${encodeURIComponent(record.userId)}` })
}
function recordObservation() { uni.switchTab({ url: '/pages/observe/index' }) }

function goBack() {
  const returnToCommunity = () => uni.switchTab({ url: '/pages/community/index' })
  if (getCurrentPages().length > 1) uni.navigateBack({ delta: 1, fail: returnToCommunity })
  else returnToCommunity()
}

async function chooseLocation() {
  try {
    const selection = await mapService.chooseLocation()
    currentLocation.value = selection.point
    await loadNearby()
  } catch (_) {
    uni.showToast({ title: '未更改当前位置', icon: 'none' })
  }
}
function openMore() { uni.showActionSheet({ itemList: ['刷新附近观察', '位置隐私说明', '地图数据说明'], success: ({ tapIndex }) => { if (tapIndex === 0) locate(true); if (tapIndex === 1) uni.showModal({ title: '位置隐私', content: '公开地图仅显示模糊坐标，敏感物种的位置会进一步降低精度。', showCancel: false }); if (tapIndex === 2) uni.showToast({ title: '地图标记会随真实 GPS 数据更新', icon: 'none' }) } }) }
function showMoreCategories() { uni.showActionSheet({ itemList: ['真菌', '鱼类'], success: ({ tapIndex }) => { if (tapIndex === 0) selectCategory('fungi'); else uni.showToast({ title: '附近暂时没有鱼类记录', icon: 'none' }) } }) }
function toggleLayer() { mapType.value = mapType.value === 'normal' ? 'satellite' : 'normal'; uni.showToast({ title: mapType.value === 'satellite' ? '已切换卫星图' : '已切换标准图', icon: 'none' }) }

function focusMapMarker(marker) {
  const record = records.value.find(item => item.id === marker.id)
  if (record) focusRecord(record)
}

async function recenter() { await locate(true); mapCanvas.value?.recenter() }
async function locate(showFeedback) {
  try {
    const location = await mapService.getCurrentLocation()
    currentLocation.value = location.point
    await loadNearby()
    if (showFeedback) uni.showToast({ title: '已回到当前位置', icon: 'success' })
  } catch (_) {
    await loadNearby()
    if (showFeedback) uni.showToast({ title: '已使用辽东湾示例位置', icon: 'none' })
  }
}

async function loadNearby() {
  try {
    const items = await observationsApi.nearby(currentLocation.value.latitude, currentLocation.value.longitude, radiusKm.value)
    records.value = (items || []).map((item, index) => normalizeApiRecord(item, index))
    selectedId.value = records.value[0]?.id || ''
  } catch (error) { records.value = []; uni.showToast({ title: error.message || '附近观察加载失败', icon: 'none' }) }
}

function normalizeApiRecord(item, index) {
  const positions = [{ left: '61%', top: '17%' }, { left: '21%', top: '55%' }, { left: '34%', top: '18%' }, { left: '39%', top: '65%' }, { left: '68%', top: '69%' }]
  const categoryMap = { '动物': 'animal', '哺乳动物': 'animal', '植物': 'plant', '鸟类': 'bird', '昆虫': 'insect', '真菌': 'fungi', '菌类': 'fungi' }
  const created = item.created_at ? new Date(item.created_at) : new Date()
  return {
    id: item.id,
    postId: item.post_id,
    userId: item.user_id,
    category: categoryMap[item.species?.category] || 'animal',
    name: item.species?.name || '待鉴定物种',
    scientificName: item.species?.scientific_name || '',
    location: item.address || '位置已模糊处理',
    observer: item.observer?.name || '自然观察者',
    distance: Number(item.distance_km || 0),
    relativeTime: relativeTime(created),
    time: `${String(created.getHours()).padStart(2, '0')}:${String(created.getMinutes()).padStart(2, '0')}`,
    image: item.image_url,
    avatar: item.observer?.avatar_url,
    verified: item.verification_status === 'confirmed',
    latitude: Number(item.latitude), longitude: Number(item.longitude),
    clusterCount: 1, marker: positions[index % positions.length],
  }
}
function relativeTime(date) { const minutes = Math.max(1, Math.round((Date.now() - date.getTime()) / 60000)); if (minutes < 60) return `${minutes} 分钟前`; if (minutes < 1440) return `${Math.floor(minutes / 60)} 小时前`; return `${Math.floor(minutes / 1440)} 天前` }
</script>

<style lang="scss" scoped>
@import '../../styles/tokens.scss';

.nearby-page{min-height:100vh;padding-bottom:calc(104rpx + env(safe-area-inset-bottom));overflow:hidden;background:#fff;color:#172119}.nearby-page button{margin:0!important;padding:0;border:0;background:transparent;box-shadow:none;line-height:normal}.nearby-page button:after{display:none!important}
.nearby-header{height:162rpx;padding-left:29rpx;padding-right:29rpx;display:flex;align-items:center;border-bottom:1rpx solid #edf0ed;background:#fff}.header-circle{width:54rpx;height:54rpx;flex:none;display:flex!important;align-items:center;justify-content:center;border:1rpx solid #e2e7e2!important;border-radius:50%!important;background:#fff!important;box-shadow:0 5rpx 16rpx rgba(32,53,38,.055)!important}.back-button i{width:15rpx;height:15rpx;transform:rotate(45deg);border-left:3rpx solid #111a14;border-bottom:3rpx solid #111a14}.header-copy{flex:1;min-width:0;margin-left:21rpx}.header-copy>text{display:block;font-family:Georgia,'Songti SC','Noto Serif SC',serif;font-size:31rpx;font-weight:700}.header-copy>button{height:32rpx;display:flex!important;align-items:center;gap:5rpx;color:#657068;font-size:15rpx}.header-copy b{color:#347045;font-weight:700}.tiny-pin{position:relative;width:11rpx;height:14rpx;border:1.5rpx solid #6c9978;border-radius:8rpx 8rpx 9rpx 9rpx;clip-path:polygon(0 0,100% 0,100% 68%,50% 100%,0 68%)}.tiny-pin:after{content:'';position:absolute;left:3rpx;top:3rpx;width:3rpx;height:3rpx;border-radius:50%;background:#6c9978}.down-arrow{width:8rpx;height:8rpx;transform:rotate(45deg);border-right:1.5rpx solid currentColor;border-bottom:1.5rpx solid currentColor}.header-actions{display:flex;gap:12rpx}.search-icon{position:relative;width:22rpx;height:22rpx;border:2.5rpx solid #111813;border-radius:50%}.search-icon:after{content:'';position:absolute;right:-8rpx;bottom:-5rpx;width:9rpx;height:2.5rpx;transform:rotate(45deg);border-radius:2rpx;background:#111813}.funnel-icon{position:relative;width:23rpx;height:20rpx;clip-path:polygon(0 0,100% 0,62% 45%,62% 84%,42% 100%,42% 45%);background:#121914}.funnel-icon:after{content:'';position:absolute;inset:3rpx;background:#fff;clip-path:inherit}.more-button{gap:4rpx}.more-button i{width:4rpx;height:4rpx;border-radius:50%;background:#182019}
.category-scroll{height:82rpx;border-bottom:1rpx solid #edf0ed;background:#fff}.category-track{height:100%;padding:13rpx 28rpx;display:flex;gap:10rpx;width:max-content}.category-chip{height:53rpx;padding:0 19rpx!important;display:flex!important;align-items:center;gap:10rpx;border:1rpx solid #e1e6e1!important;border-radius:27rpx!important;color:#1d271f;background:#fff!important;font-size:17rpx;white-space:nowrap}.category-chip.active{border-color:#eff3ee!important;color:#245f35;background:#f0f4ef!important;font-weight:700}.category-symbol{width:20rpx;text-align:center;color:#1d4b2a;font-family:Georgia,serif;font-size:21rpx}.plus-symbol{color:#aab2ac}.category-chip .down-arrow{margin-left:4rpx}
.map-panel{position:relative;height:368rpx;overflow:hidden;background:#dfeae0}.map-background,.map-wash{position:absolute;inset:0;width:100%;height:100%}.map-wash{pointer-events:none;background:linear-gradient(90deg,rgba(239,245,235,.12),transparent 58%,rgba(174,217,232,.08))}.map-label{position:absolute;z-index:2;color:#5c6f61;font-size:16rpx;line-height:1.5;text-align:center}.mountain-label{left:44rpx;top:61rpx}.bay-label{right:24rpx;top:94rpx;color:#2d79b4;font-size:21rpx}.park-label{left:31rpx;bottom:18rpx;color:#6b796d;font-size:14rpx}.radius-circle{position:absolute;z-index:2;left:51%;top:57%;width:245rpx;height:245rpx;border:1.5rpx solid rgba(55,121,70,.57);border-radius:50%;background:rgba(83,135,87,.13);transform-origin:center}.range-line{position:absolute;z-index:4;left:51%;top:57%;width:117rpx;height:1rpx;border-top:1rpx solid rgba(54,117,67,.64)}.range-line i{position:absolute;right:0;top:-4rpx;width:8rpx;height:8rpx;border-radius:50%;background:#467b4d}.range-line text{position:absolute;right:-5rpx;top:-17rpx;padding:6rpx 10rpx;border-radius:12rpx;color:#fff;background:#376d3f;font-size:15rpx;transform:translateX(100%)}.current-pin{position:absolute;z-index:6;left:51%;top:57%;width:45rpx;height:55rpx;transform:translate(-50%,-50%);filter:drop-shadow(0 6rpx 7rpx rgba(32,71,40,.25))}.current-pin:after{content:'';position:absolute;left:7rpx;bottom:0;width:31rpx;height:31rpx;transform:rotate(45deg);border-radius:50% 50% 50% 2rpx;background:#fff}.current-pin i{position:absolute;z-index:2;left:6rpx;top:0;width:34rpx;height:34rpx;border:4rpx solid #fff;border-radius:50%;background:#3e884b}.current-pin b{position:absolute;z-index:3;left:19rpx;top:13rpx;width:9rpx;height:9rpx;border-radius:50%;background:#fff}.cluster-marker{position:absolute;z-index:5;width:66rpx;height:66rpx;transform:translate(-50%,-50%);border:3rpx solid #fff!important;border-radius:50%!important;background:#fff!important;box-shadow:0 5rpx 12rpx rgba(37,60,43,.18)!important;transition:transform .18s ease}.cluster-marker.selected{transform:translate(-50%,-50%) scale(1.09)}.cluster-marker image{width:100%;height:100%;border-radius:50%}.cluster-marker text{position:absolute;right:-7rpx;bottom:-2rpx;width:28rpx;height:28rpx;display:flex;align-items:center;justify-content:center;border:2rpx solid #fff;border-radius:50%;color:#fff;background:#356d3e;font-size:14rpx}.map-dot{position:absolute;z-index:3;width:14rpx;height:14rpx;border:2rpx solid #fff;border-radius:50%;background:#3f7447;box-shadow:0 2rpx 5rpx rgba(32,63,38,.18)}.map-controls{position:absolute;z-index:7;right:24rpx;bottom:20rpx;width:58rpx;overflow:hidden;border-radius:29rpx;background:#fff;box-shadow:0 7rpx 18rpx rgba(31,53,37,.14)}.map-controls button{width:58rpx;height:58rpx;display:flex!important;align-items:center;justify-content:center}.map-controls button+button{border-top:1rpx solid #e6e9e6}.target-icon{position:relative;width:24rpx;height:24rpx;border:2.5rpx solid currentColor;border-radius:50%}.target-icon:before,.target-icon:after{content:'';position:absolute;background:currentColor}.target-icon:before{left:9rpx;top:-7rpx;width:3rpx;height:34rpx}.target-icon:after{left:-7rpx;top:9rpx;width:34rpx;height:3rpx}.target-icon b{position:absolute;left:6rpx;top:6rpx;width:8rpx;height:8rpx;border-radius:50%;background:currentColor}.layer-icon{position:relative;width:28rpx;height:18rpx;transform:rotate(30deg);border:2rpx solid #111a14;border-radius:2rpx}.layer-icon:before,.layer-icon b,.layer-icon em{content:'';position:absolute;left:-2rpx;width:28rpx;height:18rpx;border:2rpx solid #111a14;border-radius:2rpx}.layer-icon:before{top:5rpx}.layer-icon b{top:10rpx}.layer-icon em{display:none}
.records-sheet{position:relative;z-index:10;margin-top:-1rpx;min-height:600rpx;padding:0 28rpx 26rpx;border-radius:29rpx 29rpx 0 0;background:#fff;box-shadow:0 -8rpx 25rpx rgba(28,48,33,.055)}.sheet-handle{width:49rpx;height:5rpx;margin:0 auto;border-radius:5rpx;background:#91a099}.records-heading{height:122rpx;display:flex;align-items:center;justify-content:space-between}.records-heading>view>view{display:flex;align-items:center;gap:12rpx}.records-heading>view>view>text{font-family:Georgia,'Songti SC','Noto Serif SC',serif;font-size:29rpx;font-weight:700}.info-icon{width:20rpx;height:20rpx;display:flex;align-items:center;justify-content:center;border:1.5rpx solid #8a978e;border-radius:50%;color:#77847a;font-family:Georgia,serif;font-size:13rpx;font-style:normal}.records-heading>view>text{display:block;margin-top:9rpx;color:#687169;font-size:17rpx}.records-heading>button{display:flex!important;align-items:center;gap:13rpx;font-size:17rpx}.record-list{display:flex;flex-direction:column;gap:12rpx}.record-row{width:100%;height:156rpx;padding:9rpx!important;display:grid!important;grid-template-columns:160rpx minmax(0,1fr) 76rpx;gap:17rpx;border:1rpx solid #e5e9e5!important;border-radius:16rpx!important;background:#fff!important;text-align:left;transition:transform .18s ease,border-color .18s ease}.record-row:active{transform:scale(.99)}.record-row.selected{border-color:rgba(55,116,66,.35)!important}.record-photo{width:160rpx;height:138rpx;border-radius:12rpx;background:#edf1ed}.record-copy{min-width:0;padding-top:4rpx}.record-name{display:flex;align-items:center;gap:9rpx}.record-name>text{overflow:hidden;font-size:20rpx;font-weight:700;text-overflow:ellipsis;white-space:nowrap}.verified-icon{width:19rpx;height:19rpx;flex:none;display:flex;align-items:center;justify-content:center;border-radius:50%;color:#fff;background:#347244;font-size:11rpx;font-style:normal}.scientific-name{display:block;margin-top:8rpx;overflow:hidden;color:#68716a;font-family:Georgia,serif;font-size:16rpx;font-style:italic;text-overflow:ellipsis;white-space:nowrap}.record-meta{height:29rpx;margin-top:6rpx;display:flex;align-items:center;gap:8rpx;overflow:hidden;color:#69726b;font-size:14rpx}.record-meta text{overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.row-pin{position:relative;width:13rpx;height:17rpx;flex:none;border:1.5rpx solid #374139;border-radius:8rpx 8rpx 9rpx 9rpx;clip-path:polygon(0 0,100% 0,100% 68%,50% 100%,0 68%)}.row-pin b{position:absolute;left:4rpx;top:4rpx;width:3rpx;height:3rpx;border-radius:50%;background:#374139}.observer-meta{margin-top:0}.observer-meta>text:first-child{color:#465048}.mini-location{width:9rpx;height:9rpx;transform:rotate(45deg);border-radius:50% 50% 50% 0;background:#c3cac4}.record-side{display:flex;flex-direction:column;align-items:flex-end;padding-top:6rpx}.record-side>text:first-child{color:#5e6861;font-size:15rpx}.record-side>text:nth-child(2){margin-top:13rpx;color:#7b837d;font-size:14rpx;white-space:nowrap}.record-side image{width:39rpx;height:39rpx;margin-top:auto;border:1rpx solid #e0e5e1;border-radius:50%}.empty-state{padding:65rpx 20rpx;text-align:center}.empty-state text{display:block}.empty-state text:first-child{font-size:19rpx;font-weight:700}.empty-state text:nth-child(2){margin-top:10rpx;color:#7b847d;font-size:15rpx}.empty-state button{height:42rpx;margin:22rpx auto 0!important;padding:0 22rpx!important;border-radius:21rpx!important;color:#fff;background:#3f7848!important;font-size:15rpx}
.nearby-actions{position:fixed;z-index:100;left:0;right:0;bottom:0;height:calc(94rpx + env(safe-area-inset-bottom));padding:0 42rpx env(safe-area-inset-bottom);display:grid;grid-template-columns:1fr 100rpx 1fr;align-items:center;border-radius:29rpx 29rpx 0 0;background:rgba(255,255,255,.98);box-shadow:0 -8rpx 27rpx rgba(27,47,32,.09)}.nearby-actions>button{height:70rpx;display:flex!important;align-items:center;justify-content:center;gap:14rpx;color:#132018;font-size:19rpx;font-weight:600}.nearby-actions>button:first-child{color:#246737}.primary-location{position:relative;top:-16rpx;width:76rpx!important;height:76rpx!important;justify-self:center;border:5rpx solid #fff!important;border-radius:50%!important;color:#fff;background:#367642!important;box-shadow:0 8rpx 18rpx rgba(33,83,45,.24)!important}.location-pin{position:relative;width:30rpx;height:36rpx;border:3rpx solid currentColor;border-radius:17rpx 17rpx 20rpx 20rpx;clip-path:polygon(0 0,100% 0,100% 68%,50% 100%,0 68%)}.location-pin b{position:absolute;left:9rpx;top:9rpx;width:7rpx;height:7rpx;border-radius:50%;background:currentColor}.camera-icon{position:relative;width:29rpx;height:23rpx;border:2.5rpx solid currentColor;border-radius:4rpx}.camera-icon:before{content:'';position:absolute;left:7rpx;top:-7rpx;width:12rpx;height:7rpx;border:2.5rpx solid currentColor;border-bottom:0;border-radius:3rpx 3rpx 0 0}.camera-icon b{position:absolute;left:8rpx;top:5rpx;width:9rpx;height:9rpx;border:2rpx solid currentColor;border-radius:50%}.nearby-actions .target-icon{width:24rpx;height:24rpx}
.overlay{position:fixed;z-index:180;inset:0;display:flex;align-items:flex-end;background:rgba(17,28,20,.3)}.search-sheet,.filter-sheet{width:100%;padding:12rpx 28rpx calc(28rpx + env(safe-area-inset-bottom));border-radius:28rpx 28rpx 0 0;background:#fff;box-shadow:0 -12rpx 42rpx rgba(23,43,28,.14)}.search-sheet{min-height:270rpx}.search-box{height:62rpx;display:flex;align-items:center;gap:14rpx;padding:0 16rpx;border-radius:18rpx;background:#f0f3ef}.search-box .search-icon{width:19rpx;height:19rpx;border-width:2rpx}.search-box input{flex:1;height:58rpx;font-size:17rpx}.search-box button{color:#347044;font-size:16rpx}.search-summary{margin-top:27rpx}.search-summary text{display:block}.search-summary text:first-child{font-size:18rpx;font-weight:700}.search-summary text:last-child{margin-top:8rpx;color:#768078;font-size:15rpx}.filter-sheet{min-height:420rpx}.filter-title{display:flex;align-items:center;justify-content:space-between;font-size:20rpx;font-weight:700}.filter-title button{color:#487a51;font-size:15rpx}.filter-label{display:block;margin-top:28rpx;font-size:16rpx;font-weight:700}.radius-options{display:grid;grid-template-columns:repeat(4,1fr);gap:10rpx;margin-top:12rpx}.radius-options button{height:47rpx;border:1rpx solid #dfe5df!important;border-radius:15rpx!important;color:#5d6760;background:#fff!important;font-size:15rpx}.radius-options button.active{border-color:#477a50!important;color:#27683a;background:#eff5ef!important}.verified-filter{height:74rpx;margin-top:18rpx;display:flex;align-items:center;justify-content:space-between;border-top:1rpx solid #edf0ed;font-size:16rpx}.apply-filter{width:100%;height:52rpx;border-radius:18rpx!important;color:#fff;background:#3c7747!important;font-size:17rpx;font-weight:700}
@media(prefers-reduced-motion:reduce){.cluster-marker,.record-row{transition:none}}
/* #ifdef H5 */
@media(min-width:700px){.nearby-actions,.overlay{left:50%;right:auto;width:440px;transform:translateX(-50%)}}
/* #endif */
</style>
