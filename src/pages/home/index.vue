<template>
  <view class="explore-page">
    <view class="explore-header safe-top">
      <view class="brand-block">
        <text class="brand-name">Earth Atlas</text>
        <text class="brand-tagline">探索生命 · 连接自然</text>
      </view>
      <view class="header-actions">
        <button class="location-button" aria-label="当前位置" @tap="showLocation">
          <view class="location-pin"><i /></view>
          <view class="location-copy">
            <text>大连市 · 星海湾</text>
            <view><text>18°C</text><text>晴朗</text><i class="sun-icon" /></view>
          </view>
          <i class="down-chevron" />
        </button>
        <view class="header-divider" />
        <button class="notification-button" aria-label="通知" @tap="showNotifications">
          <view class="bell-icon"><i /></view>
        </button>
      </view>
    </view>

    <view class="home-main">
      <view :class="['hero-card', { loaded: heroReady, failed: heroFailed }]" @tap="openSpecies(featuredSpecies)">
        <image class="hero-photo" :src="heroImage" mode="aspectFill" @load="heroReady = true" @error="heroFailed = true" />
        <view class="hero-scrim" />
        <view class="hero-skeleton" />
        <view class="hero-copy">
          <text class="today-label">今日发现</text>
          <view class="hero-title-line"><text>斑海豹</text><b>LC</b></view>
          <text class="hero-english">Spotted Seal</text>
          <text class="hero-latin">Phoca largha</text>
          <view class="hero-place"><view class="mini-pin"><i /></view><text>渤海 · 大连</text></view>
          <button class="hero-cta" @tap.stop="openSpecies(featuredSpecies)"><text>了解更多</text><i /></button>
        </view>
        <image v-if="heroFailed" class="fallback-seal" :src="sealFallback" mode="aspectFit" />
        <view class="hero-dots" aria-hidden="true"><i /><i class="active" /><i /><i /></view>
      </view>

      <view class="content-section nearby-species">
        <view class="section-header">
          <text>附近物种</text>
          <button @tap="openAtlas">查看全部 <i /></button>
        </view>
        <scroll-view class="species-scroll" scroll-x :show-scrollbar="false">
          <view class="species-track">
            <button v-for="item in species" :key="item.slug" class="species-card" @tap="openSpecies(item)">
              <view class="species-image-wrap"><image :src="item.image" mode="aspectFit" /></view>
              <view class="distance-chip"><view class="mini-pin"><i /></view><text>{{ item.distance }}</text></view>
              <text class="species-name">{{ item.name }}</text>
              <text class="species-latin">{{ item.latin }}</text>
            </button>
          </view>
        </scroll-view>
      </view>

      <view class="content-section nearby-ecosystems">
        <view class="section-header">
          <view class="section-title-with-info"><text>附近生态圈</text><button aria-label="生态圈说明" @tap="showEcosystemHelp">i</button></view>
          <button @tap="openNetwork">查看全部 <i /></button>
        </view>
        <scroll-view class="ecosystem-scroll" scroll-x :show-scrollbar="false">
          <view class="ecosystem-track">
            <button v-for="(item, index) in ecosystems" :key="item.name" class="ecosystem-card" @tap="openNetwork">
              <image :src="item.image" mode="aspectFill" />
              <view class="ecosystem-scrim" />
              <text v-if="index === 0" class="nearest-badge">最近</text>
              <view class="ecosystem-copy">
                <text class="ecosystem-name">{{ item.name }}</text>
                <text class="ecosystem-count">{{ item.count }} 种生物</text>
                <view class="progress-row"><text>探索度 {{ item.progress }}%</text><view class="progress-line"><i :style="{ width: `${item.progress}%` }" /></view></view>
              </view>
            </button>
          </view>
        </scroll-view>
      </view>

      <view class="network-card" @tap="openNetwork">
        <view class="network-visual" aria-hidden="true">
          <image class="network-globe-image" :src="networkGlobeImage" mode="aspectFit" />
        </view>
        <view class="network-copy">
          <text class="network-en">Earth Network</text>
          <text class="network-cn">地球生命网络</text>
          <text class="network-description">探索物种如何在生态系统中连接<br />了解生命在地球上的分布与关系</text>
        </view>
        <button class="network-button" aria-label="进入地球生命网络" @tap.stop="openNetwork"><i /></button>
      </view>
    </view>

    <BottomTabBar current="explore" />
  </view>
</template>

<script setup>
import { ref } from 'vue'
import BottomTabBar from '../../components/BottomTabBar.vue'
import heroImage from '../../assets/home/explore-seal-hero-v2.png'
import networkGlobeImage from '../../assets/home/earth-network-globe-v2.png'
import sealFallback from '../../assets/animals/phoca _largha.png'
import heronImage from '../../assets/home/species-grey-heron.jpg'
import kingfisherImage from '../../assets/community/kingfisher-02.jpg'
import deerImage from '../../assets/animals/cervus_nippon.png'
import plantsImage from '../../assets/category/plants.png'
import fishImage from '../../assets/category/fish.png'
import wetlandImage from '../../assets/community/wetland-birdwatching.png'
import forestImage from '../../assets/community/kingfisher-01.jpg'
import cityGreenImage from '../../assets/community/kingfisher-03.jpg'

const heroReady = ref(false)
const heroFailed = ref(false)

const featuredSpecies = { slug: 'phoca-largha' }
const species = [
  { slug: 'alcedo-atthis', name: '翠鸟', latin: 'Alcedo atthis', distance: '320 m', image: kingfisherImage },
  { slug: 'ardea-cinerea', name: '苍鹭', latin: 'Ardea cinerea', distance: '580 m', image: heronImage },
  { slug: 'cervus-nippon', name: '梅花鹿', latin: 'Cervus nippon', distance: '1.1 km', image: deerImage },
  { slug: 'suaeda-salsa', name: '海滨碱蓬', latin: 'Suaeda salsa', distance: '1.3 km', image: plantsImage },
  { slug: 'gadus-morhua', name: '大西洋鳕鱼', latin: 'Gadus morhua', distance: '1.6 km', image: fishImage },
]

const ecosystems = [
  { name: '海岸潮间带', count: 86, progress: 72, image: heroImage },
  { name: '河口湿地', count: 63, progress: 48, image: wetlandImage },
  { name: '城市绿地', count: 47, progress: 35, image: cityGreenImage },
  { name: '山地森林', count: 78, progress: 20, image: forestImage },
]

const openAtlas = () => uni.reLaunch({ url: '/pages/atlas/index' })
const openNetwork = () => uni.navigateTo({ url: '/pages/network/index' })
const openSpecies = item => uni.navigateTo({ url: `/pages/species/detail?id=${encodeURIComponent(item.slug)}` })
const showLocation = () => uni.showToast({ title: '当前定位：大连市星海湾', icon: 'none' })
const showNotifications = () => uni.showToast({ title: '暂无新通知', icon: 'none' })
const showEcosystemHelp = () => uni.showToast({ title: '生态圈进度来自你在附近的观察记录', icon: 'none' })
</script>

<style lang="scss" scoped>
@import '../../styles/tokens.scss';

.explore-page{min-height:100vh;padding:0 34rpx calc(142rpx + env(safe-area-inset-bottom));overflow:hidden;background:#fff;color:#17352a}.explore-page button{margin:0!important;padding:0;border:0!important;background:transparent!important;box-shadow:none!important;line-height:normal}.explore-page button:after{display:none!important}
.explore-header{height:123rpx;display:flex;align-items:center;justify-content:space-between}.brand-name{display:block;color:#153f2f;font-family:Georgia,'Noto Serif SC',serif;font-size:38rpx;font-weight:700;letter-spacing:-1rpx;line-height:1}.brand-tagline{display:block;margin-top:10rpx;color:#254c3d;font-size:17rpx;font-weight:650;letter-spacing:.6rpx}.header-actions{display:flex;align-items:center;gap:17rpx}.location-button{display:flex;align-items:center;color:#183d30}.location-copy>text{display:block;text-align:right;font-size:16rpx;font-weight:700;white-space:nowrap}.location-copy>view{margin-top:7rpx;display:flex;align-items:center;justify-content:flex-end;gap:8rpx;font-size:14rpx}.location-pin,.mini-pin{position:relative;width:15rpx;height:19rpx;margin-right:8rpx;transform:rotate(-45deg);border:2rpx solid currentColor;border-radius:50% 50% 50% 0}.location-pin i,.mini-pin i{position:absolute;left:4rpx;top:4rpx;width:4rpx;height:4rpx;border:1.5rpx solid currentColor;border-radius:50%}.down-chevron{width:7rpx;height:7rpx;margin-left:8rpx;transform:rotate(45deg) translateY(-2rpx);border-right:2rpx solid currentColor;border-bottom:2rpx solid currentColor}.sun-icon{position:relative;width:10rpx;height:10rpx;border:1.5rpx solid #d29b45;border-radius:50%}.sun-icon:after{content:'';position:absolute;inset:-5rpx;border:1.5rpx dotted #d29b45;border-radius:50%}.header-divider{width:1rpx;height:42rpx;background:#d7ddd8}.notification-button{width:34rpx;height:42rpx;display:flex;align-items:center;justify-content:flex-end}.bell-icon{position:relative;width:21rpx;height:24rpx;border:2rpx solid #173d2f;border-bottom:0;border-radius:14rpx 14rpx 4rpx 4rpx}.bell-icon:before{content:'';position:absolute;left:-5rpx;right:-5rpx;bottom:-4rpx;height:2rpx;border-radius:2rpx;background:#173d2f}.bell-icon:after{content:'';position:absolute;left:7rpx;bottom:-10rpx;width:6rpx;height:4rpx;border-radius:0 0 5rpx 5rpx;background:#173d2f}.bell-icon i{position:absolute;right:-5rpx;top:-5rpx;width:8rpx;height:8rpx;border:2rpx solid #fff;border-radius:50%;background:#e96e60}
.hero-card{position:relative;height:480rpx;overflow:hidden;border-radius:34rpx;background:#e9f0ed;box-shadow:0 13rpx 35rpx rgba(30,62,43,.11);transform:translateZ(0)}.hero-photo,.hero-scrim,.hero-skeleton{position:absolute;inset:0;width:100%;height:100%}.hero-photo{opacity:0;transition:opacity .45s ease}.hero-card.loaded .hero-photo{opacity:1}.hero-scrim{z-index:1;background:linear-gradient(90deg,rgba(249,252,251,.98) 0%,rgba(249,252,251,.9) 30%,rgba(249,252,251,.34) 49%,rgba(249,252,251,0) 68%)}.hero-skeleton{background:linear-gradient(100deg,#edf2ef 20%,#f6f8f7 38%,#edf2ef 58%);background-size:200% 100%}.hero-card.loaded .hero-skeleton,.hero-card.failed .hero-skeleton{display:none}.hero-copy{position:absolute;z-index:3;left:31rpx;top:31rpx}.today-label{display:inline-flex;padding:7rpx 13rpx;border-radius:999rpx;color:#fff;background:#2e7d52;font-size:15rpx;font-weight:700}.hero-title-line{margin-top:17rpx;display:flex;align-items:center;gap:11rpx}.hero-title-line>text{font-family:Georgia,'Noto Serif SC',serif;font-size:38rpx;font-weight:700;letter-spacing:.5rpx}.hero-title-line b{width:29rpx;height:29rpx;display:flex;align-items:center;justify-content:center;border-radius:50%;color:#fff;background:#327c51;font-size:11rpx}.hero-english{display:block;margin-top:5rpx;font-family:Georgia,serif;font-size:24rpx}.hero-latin{display:block;margin-top:4rpx;color:#365d4d;font-family:Georgia,serif;font-size:15rpx;font-style:italic}.hero-place{margin-top:18rpx;display:flex;align-items:center;color:#345548;font-size:15rpx}.mini-pin{width:11rpx;height:14rpx;margin-right:7rpx;border-width:1.5rpx}.mini-pin i{left:3rpx;top:3rpx;width:3rpx;height:3rpx;border-width:1rpx}.explore-page .hero-cta{height:42rpx;margin-top:18rpx!important;padding:0 17rpx!important;display:flex;align-items:center;gap:18rpx;border-radius:21rpx!important;color:#2b7048;background:rgba(255,255,255,.94)!important;box-shadow:0 7rpx 18rpx rgba(30,69,46,.1)!important;font-size:16rpx;font-weight:700}.hero-cta i,.section-header>button i,.network-button i{width:7rpx;height:7rpx;transform:rotate(-45deg);border-right:2rpx solid currentColor;border-bottom:2rpx solid currentColor}.fallback-seal{position:absolute;z-index:2;right:-36rpx;bottom:-6rpx;width:430rpx;height:330rpx}.hero-dots{position:absolute;z-index:3;left:50%;bottom:12rpx;display:flex;align-items:center;gap:6rpx}.hero-dots i{width:7rpx;height:7rpx;border-radius:50%;background:rgba(255,255,255,.7)}.hero-dots .active{width:17rpx;border-radius:7rpx;background:#fff}
.content-section{margin-top:41rpx}.section-header{height:32rpx;margin-bottom:15rpx;display:flex;align-items:center;justify-content:space-between}.section-header>text,.section-title-with-info>text{font-family:Georgia,'Noto Serif SC',serif;font-size:26rpx;font-weight:700}.section-header>button{display:flex;align-items:center;gap:8rpx;color:#347949;font-size:16rpx;font-weight:650}.section-title-with-info{display:flex;align-items:center;gap:8rpx}.explore-page .section-title-with-info button{width:18rpx;height:18rpx;display:flex;align-items:center;justify-content:center;border:1.5rpx solid #7a847e!important;border-radius:50%!important;color:#6d7871;font-family:Georgia,serif;font-size:12rpx}
.species-scroll,.ecosystem-scroll{width:calc(100% + 34rpx)}.species-track,.ecosystem-track{display:flex;gap:12rpx;width:max-content;padding-right:34rpx}.explore-page .species-card{position:relative;width:151rpx;height:178rpx;padding:7rpx 8rpx 9rpx!important;border-radius:26rpx!important;background:linear-gradient(150deg,#fbfcfb,#f0f3f0)!important;box-shadow:0 7rpx 20rpx rgba(29,54,36,.07)!important;text-align:center;transition:transform .18s ease}.species-card:active,.ecosystem-card:active,.network-card:active{transform:scale(.985)}.species-image-wrap{height:98rpx;display:flex;align-items:center;justify-content:center;overflow:hidden}.species-image-wrap image{width:100%;height:100%}.distance-chip{position:absolute;left:50%;top:83rpx;height:25rpx;padding:0 8rpx;transform:translateX(-50%);display:flex;align-items:center;border-radius:13rpx;color:#347c50;background:rgba(255,255,255,.95);box-shadow:0 3rpx 10rpx rgba(26,59,39,.1);font-size:13rpx;white-space:nowrap}.distance-chip .mini-pin{margin-right:5rpx}.species-name,.species-latin{display:block}.species-name{margin-top:6rpx;font-size:17rpx;font-weight:800}.species-latin{margin-top:3rpx;overflow:hidden;color:#5d655f;font-family:Georgia,serif;font-size:12rpx;font-style:italic;text-overflow:ellipsis;white-space:nowrap}
.explore-page .ecosystem-card{position:relative;width:260rpx;height:188rpx;overflow:hidden;border-radius:26rpx!important;background:#254535!important;box-shadow:0 8rpx 22rpx rgba(23,49,31,.1)!important;text-align:left;transition:transform .18s ease}.ecosystem-card>image,.ecosystem-scrim{position:absolute;inset:0;width:100%;height:100%}.ecosystem-scrim{background:linear-gradient(180deg,rgba(10,25,15,.02) 24%,rgba(10,25,15,.9) 100%)}.nearest-badge{position:absolute;left:13rpx;top:12rpx;padding:5rpx 10rpx;border-radius:12rpx;color:#fff;background:rgba(47,119,70,.9);font-size:13rpx}.ecosystem-copy{position:absolute;left:15rpx;right:15rpx;bottom:12rpx;color:#fff}.ecosystem-copy>text{display:block}.ecosystem-name{font-size:20rpx;font-weight:800}.ecosystem-count{margin-top:4rpx;font-size:14rpx}.progress-row{margin-top:9rpx;display:grid;grid-template-columns:auto 1fr;align-items:center;gap:9rpx;font-size:13rpx}.progress-line{height:5rpx;overflow:hidden;border-radius:5rpx;background:rgba(255,255,255,.25)}.progress-line i{display:block;height:100%;border-radius:inherit;background:#8fd4a9}
.network-card{position:relative;height:178rpx;margin-top:41rpx;overflow:hidden;border:1rpx solid rgba(35,73,48,.05);border-radius:30rpx;background:linear-gradient(115deg,#eef4ef,#f8faf8);box-shadow:0 9rpx 28rpx rgba(31,60,39,.09);transition:transform .18s ease}.network-card:before{content:'';position:absolute;right:65rpx;top:-58rpx;width:180rpx;height:180rpx;border-radius:50%;background:radial-gradient(circle,rgba(105,164,128,.1),transparent 68%)}.network-visual{position:absolute;left:5rpx;top:0;width:190rpx;height:178rpx}.network-globe-image{display:block;width:100%;height:100%;filter:drop-shadow(0 9rpx 17rpx rgba(38,88,57,.12))}.network-copy{position:absolute;left:205rpx;top:23rpx}.network-copy>text{display:block;color:#173e30}.network-en{font-family:Georgia,serif;font-size:23rpx;font-weight:700}.network-cn{margin-top:4rpx;font-size:16rpx;font-weight:800}.network-description{margin-top:9rpx;color:#456154!important;font-size:11rpx;line-height:1.6}.explore-page .network-button{position:absolute;right:19rpx;top:58rpx;width:52rpx;height:52rpx;display:flex;align-items:center;justify-content:center;border-radius:50%!important;color:#276d46;background:#fff!important;box-shadow:0 8rpx 20rpx rgba(24,63,40,.11)!important}.network-button i{width:10rpx;height:10rpx}
@media(prefers-reduced-motion:no-preference){.hero-skeleton{animation:hero-shimmer 1.3s linear infinite}}@keyframes hero-shimmer{to{background-position:-200% 0}}
@media(prefers-reduced-motion:reduce){.hero-photo,.species-card,.ecosystem-card,.network-card{transition:none}}
</style>
