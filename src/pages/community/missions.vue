<template>
  <view class="missions-page">
    <view class="top-safe" />
    <view class="page-head">
      <button class="plain-btn back" aria-label="返回" @tap="goBack">‹</button>
      <text class="page-title">自然任务 / 保护行动</text>
      <button class="plain-btn help" aria-label="帮助" @tap="showHelp">?</button>
    </view>

    <view class="state-tabs">
      <button :class="{ active: tab === 'active' }" @tap="setTab('active')">进行中</button>
      <button :class="{ active: tab === 'completed' }" @tap="setTab('completed')">已完成</button>
    </view>

    <view v-if="tab === 'active' && featuredMission" class="mission-hero">
      <image :src="featuredMission.image" mode="aspectFill" />
      <view class="hero-fade" />
      <view class="hero-copy">
        <view class="hero-eyebrow"><text class="binoculars">◉</text><text>{{ featuredMission.region }} · {{ featuredMission.organizer_name }}</text></view>
        <text class="hero-title">{{ featuredMission.title }}</text>
        <text class="hero-desc">{{ featuredMission.summary }}</text>
        <view class="hero-stats">
          <view><text>参与者</text><strong>{{ formatCount(featuredMission.participants) }}</strong></view>
          <view><text>已记录</text><strong>{{ formatCount(featuredMission.records_count) }}<small> 条</small></strong></view>
          <view><text>覆盖地区</text><strong>{{ featuredMission.covered_regions_count }}<small> 个</small></strong></view>
        </view>
        <button class="hero-cta" @tap="openMission(featuredMission)">查看任务详情 <text>→</text></button>
      </view>
      <text class="long-badge">{{ featuredMission.is_long_term ? '长期任务' : featuredMission.badge }}</text>
      <view class="hero-dots"><i /><i /><i /></view>
    </view>

    <scroll-view class="category-scroll" scroll-x :show-scrollbar="false">
      <view class="category-track">
        <button v-for="item in categories" :key="item.key" :class="['category-card', { active: category === item.key }]" @tap="setCategory(item.key)">
          <text class="category-icon">{{ item.icon }}</text><text>{{ item.label }}</text>
        </button>
      </view>
    </scroll-view>

    <view class="section-head"><text>精选任务</text><button @tap="showAll">查看全部 ›</button></view>
    <scroll-view class="featured-scroll" scroll-x :show-scrollbar="false">
      <view class="featured-track">
        <button v-for="item in filteredFeatured" :key="item.id" class="featured-card" @tap="openMission(item)">
          <view class="featured-cover"><image :src="item.image" mode="aspectFill" /><text>{{ item.badge }}</text></view>
          <view class="featured-body">
            <strong>{{ item.title }}</strong><text class="summary">{{ item.summary }}</text>
            <text class="progress-copy">进度 {{ item.progress }}%</text>
            <view class="progress"><i :style="{ width: `${item.progress}%` }" /></view>
            <view class="card-meta"><text>♧ {{ formatCount(item.participants) }} 人参与</text><text>◴ 至 {{ item.deadline }}</text></view>
          </view>
        </button>
      </view>
    </scroll-view>

    <view class="section-head latest-title"><text>最新任务</text></view>
    <view class="latest-list">
      <button v-for="item in filteredLatest" :key="item.id" class="latest-row" @tap="openMission(item)">
        <image :src="item.image" mode="aspectFill" />
        <view class="latest-copy"><strong>{{ item.title }}</strong><text>⌖ {{ item.region }}</text><text>{{ item.summary }}</text></view>
        <view class="latest-state"><text :class="`state-${item.state}`">{{ item.stateText }}</text><text>{{ item.stateNote }}</text></view>
        <text class="row-arrow">›</text>
      </button>
    </view>

    <view class="contribution-banner">
      <view class="leaf-mark">⌁</view><view><strong>参与自然任务，成为地球守护者</strong><text>你的每一次记录，都是改变世界的力量。</text></view>
      <button @tap="openContribution">我的贡献 ›</button>
    </view>

    <BottomTabBar current="community" />
  </view>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import BottomTabBar from '../../components/BottomTabBar.vue'
import { missionApi } from '../../api/missions'

const tab = ref('active')
const category = ref('all')
const categories = [
  { key: 'all', label: '全部', icon: '◉' }, { key: 'bird', label: '候鸟保护', icon: '♧' },
  { key: 'plant', label: '植物调查', icon: '♧' }, { key: 'insect', label: '昆虫监测', icon: '✣' },
  { key: 'aquatic', label: '水域生态', icon: '≈' }, { key: 'more', label: '更多分类', icon: '▦' },
]
const featured = ref([])
const latest = ref([])
const featuredMission = computed(() => featured.value[0] || latest.value[0] || null)
const filteredFeatured = computed(() => category.value === 'all' || category.value === 'more' ? featured.value : featured.value.filter(i => i.category === category.value))
const filteredLatest = computed(() => category.value === 'all' || category.value === 'more' ? latest.value : latest.value.filter(i => i.category === category.value))

onMounted(load)
async function load() {
  try {
    const data = await missionApi.home(tab.value, category.value)
    featured.value = (data?.featured || []).map(normalizeMission)
    latest.value = (data?.latest || []).map(normalizeLatest)
  } catch (error) { featured.value = []; latest.value = []; uni.showToast({ title: error.message || '任务加载失败', icon: 'none' }) }
}
function normalizeMission(item) { return { ...item, image: item.image_url, region: item.region_label || '全国范围', badge: item.status_text, deadline: item.end_date?.slice(0, 10) || '长期', participants: item.participants_count || 0, progress: item.progress_percent || 0 } }
function normalizeLatest(item) { return { ...item, image: item.image_url, region: item.region_label || '全国范围', stateText: item.status_text, stateNote: item.progress_percent != null ? `进度 ${item.progress_percent}%` : '', state: item.status || 'active' } }
function setTab(value) { tab.value = value; load() }
function setCategory(value) { category.value = value; load() }
function openMission(item) { if (item?.id) uni.navigateTo({ url: `/pages/community/event?missionId=${encodeURIComponent(item.id)}&mode=mission` }) }
function goBack() { uni.navigateBack({ fail: () => uni.reLaunch({ url: '/pages/community/index' }) }) }
function showHelp() { uni.showModal({ title: '自然任务', content: '参与任务并提交真实观察记录，经社区或机构审核后计入你的生态贡献。', showCancel: false }) }
function showAll() { category.value = 'all' }
function openContribution() { uni.showToast({ title: '贡献中心即将开放', icon: 'none' }) }
function formatCount(value) { return Number(value || 0).toLocaleString() }
</script>

<style lang="scss" scoped>
.missions-page{--green:#356f39;--deep:#173b25;min-height:100vh;max-width:880rpx;margin:0 auto;background:#fff;color:#171a17;padding:0 30rpx 150rpx;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}.top-safe{height:calc(env(safe-area-inset-top) + 22rpx)}button{border:0;background:none;margin:0;padding:0;line-height:inherit}.page-head{height:92rpx;display:grid;grid-template-columns:70rpx 1fr 70rpx;align-items:center}.page-title{font:700 34rpx/1.1 Georgia,"Songti SC",serif;letter-spacing:1rpx}.plain-btn{width:66rpx;height:66rpx;border-radius:50%;font-size:52rpx}.back{text-align:left}.help{justify-self:end;border:2rpx solid #20231f;font-size:25rpx}.state-tabs{display:flex;gap:78rpx;height:78rpx;align-items:end;border-bottom:1rpx solid #f0f2ef}.state-tabs button{position:relative;padding:0 8rpx 24rpx;font-size:26rpx;color:#656963}.state-tabs button.active{color:var(--green);font-weight:700}.state-tabs button.active:after{content:"";position:absolute;left:6rpx;right:6rpx;bottom:0;height:4rpx;border-radius:4rpx;background:var(--green)}.mission-hero{position:relative;height:342rpx;margin-top:18rpx;overflow:hidden;border-radius:28rpx;background:#edf2ed}.mission-hero>image,.hero-fade{position:absolute;inset:0;width:100%;height:100%}.hero-fade{background:linear-gradient(90deg,rgba(255,255,255,.98) 0%,rgba(255,255,255,.9) 35%,rgba(255,255,255,.18) 69%,rgba(255,255,255,0) 100%)}.hero-copy{position:relative;z-index:2;width:62%;padding:28rpx 0 0 34rpx}.hero-eyebrow{display:flex;gap:10rpx;align-items:center;font-size:20rpx}.binoculars{color:var(--green);font-size:28rpx}.hero-title{display:block;margin-top:12rpx;font:700 34rpx/1.2 Georgia,"Songti SC",serif}.hero-desc{display:block;margin-top:12rpx;font-size:20rpx;line-height:1.55}.hero-stats{display:flex;gap:31rpx;margin-top:18rpx}.hero-stats view{display:flex;flex-direction:column}.hero-stats text{font-size:16rpx;color:#70756e}.hero-stats strong{font-size:25rpx;margin-top:3rpx}.hero-stats small{font-size:15rpx;font-weight:400}.hero-cta{margin-top:18rpx;padding:11rpx 23rpx;border-radius:28rpx;background:var(--green);color:#fff;font-size:19rpx}.long-badge{position:absolute;right:18rpx;top:18rpx;padding:7rpx 14rpx;border-radius:17rpx;background:#dce9d9;color:#315d36;font-size:17rpx}.hero-dots{position:absolute;bottom:12rpx;left:50%;display:flex;gap:8rpx}.hero-dots i{width:18rpx;height:4rpx;border-radius:4rpx;background:#fff}.hero-dots i:first-child{width:30rpx;background:#7ba37b}.category-scroll{width:calc(100% + 30rpx);margin-top:20rpx}.category-track{display:flex;gap:10rpx;padding-right:30rpx}.category-card{flex:0 0 122rpx;height:98rpx;border:1rpx solid #e7ebe6;border-radius:22rpx;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:8rpx;color:#30332f;background:#fff;box-shadow:0 5rpx 18rpx rgba(28,56,34,.04);font-size:18rpx}.category-card.active{background:#f2f6f0;color:var(--green);font-weight:700}.category-icon{font-size:30rpx;color:var(--green)}.section-head{display:flex;align-items:center;justify-content:space-between;margin:28rpx 2rpx 14rpx}.section-head>text{font:700 27rpx/1 Georgia,"Songti SC",serif}.section-head button{color:var(--green);font-size:18rpx}.featured-scroll{width:calc(100% + 30rpx)}.featured-track{display:flex;gap:14rpx;padding-right:30rpx}.featured-card{flex:0 0 218rpx;overflow:hidden;text-align:left;border:1rpx solid #e8ebe7;border-radius:18rpx;background:#fff;box-shadow:0 6rpx 18rpx rgba(27,49,31,.06)}.featured-cover{position:relative;height:145rpx}.featured-cover image{width:100%;height:100%}.featured-cover>text{position:absolute;left:10rpx;top:10rpx;padding:5rpx 9rpx;border-radius:12rpx;background:rgba(52,112,58,.86);color:#fff;font-size:14rpx}.featured-body{padding:11rpx 12rpx}.featured-body strong{display:block;font-size:19rpx;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.summary{display:block;height:34rpx;margin-top:6rpx;color:#777b75;font-size:14rpx;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.progress-copy{font-size:14rpx;color:#5f645e}.progress{height:5rpx;margin:6rpx 0 12rpx;background:#e8ebe7;border-radius:5rpx}.progress i{display:block;height:100%;background:var(--green);border-radius:5rpx}.card-meta{display:flex;justify-content:space-between;color:#767b74;font-size:11rpx}.latest-title{margin-top:34rpx}.latest-list{border:1rpx solid #e8ebe7;border-radius:22rpx;overflow:hidden;background:#fff;box-shadow:0 7rpx 20rpx rgba(28,53,33,.05)}.latest-row{position:relative;width:100%;min-height:108rpx;padding:15rpx 39rpx 15rpx 16rpx;display:grid;grid-template-columns:78rpx 1fr 105rpx;gap:14rpx;align-items:center;text-align:left;border-bottom:1rpx solid #edf0ed}.latest-row:last-child{border-bottom:0}.latest-row image{width:78rpx;height:78rpx;border-radius:50%}.latest-copy{min-width:0;display:flex;flex-direction:column;gap:5rpx}.latest-copy strong{font-size:19rpx}.latest-copy text{font-size:14rpx;color:#737872;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}.latest-state{display:flex;align-items:flex-end;flex-direction:column;gap:10rpx;font-size:14rpx}.latest-state text:first-child{padding:5rpx 9rpx;border-radius:12rpx}.state-active{background:#edf4eb;color:#3d7541}.state-upcoming{background:#fff3df;color:#bd771f}.state-recruiting{background:#e9f3ff;color:#3777bd}.row-arrow{position:absolute;right:15rpx;font-size:32rpx;color:#5d635d}.contribution-banner{margin-top:28rpx;min-height:88rpx;padding:16rpx 17rpx;display:grid;grid-template-columns:58rpx 1fr auto;align-items:center;border-radius:24rpx;background:linear-gradient(100deg,#f1f7ed,#f8faf5);color:#315f37}.leaf-mark{width:50rpx;height:50rpx;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#e8f1e3;font-size:32rpx}.contribution-banner view:nth-child(2){display:flex;flex-direction:column;gap:5rpx}.contribution-banner strong{font-size:18rpx}.contribution-banner view text{font-size:14rpx;color:#555e55}.contribution-banner button{padding:11rpx 18rpx;border:1rpx solid var(--green);border-radius:24rpx;color:var(--green);font-size:16rpx}@media(min-width:700px){.missions-page{max-width:440px;padding-left:15px;padding-right:15px}.top-safe{height:22px}}
</style>
