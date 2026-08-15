<template>
  <view class="observer-page">
    <view v-if="loading" class="state-view"><view class="loader" /><text>正在读取观察者档案</text></view>
    <view v-else-if="error" class="state-view"><text class="state-icon">!</text><text>{{ error }}</text><button @tap="loadProfile">重新加载</button></view>
    <template v-else-if="profile">
      <view class="cover-wrap">
        <image class="cover" :src="assetUrl(user.cover_url)" mode="aspectFill" />
        <view class="cover-shade" />
        <view class="safe-top hero-actions">
          <button class="round-btn back" aria-label="返回" @tap="goBack"><i /></button>
          <view class="right-actions">
            <button class="round-btn" aria-label="发消息" @tap="messageObserver"><i class="chat-icon"><b /></i></button>
            <button class="round-btn" aria-label="分享主页" @tap="shareProfile"><i class="share-icon"><b /></i></button>
            <button class="round-btn dots" aria-label="更多"><i /><i /><i /></button>
          </view>
        </view>
      </view>

      <view class="profile-body">
        <view class="identity-row">
          <view class="avatar-wrap"><image :src="assetUrl(user.avatar_url)" mode="aspectFill" /><text>Lv.{{ user.level }}</text></view>
          <view class="identity-copy">
            <view class="name-row"><text>{{ user.display_name }}</text><i v-if="user.is_verified">✓</i></view>
            <text>{{ user.membership_title }} · Earth Atlas 成员</text>
            <view class="location"><i /><text>{{ user.location_name || '位置未公开' }}</text></view>
          </view>
          <button v-if="!social.is_self" :class="['follow-top', { followed: social.is_following }]" @tap="toggleFollow"><text>{{ social.is_following ? '✓' : '＋' }}</text>{{ social.is_following ? '已关注' : '关注' }}</button>
        </view>
        <view class="bio-row"><text>{{ user.bio || '这位观察者还没有写个人简介。' }}</text><view><text>关注 {{ social.following }}</text><i /><text>粉丝 {{ social.followers }}</text></view></view>

        <view class="metric-card">
          <view v-for="metric in metrics" :key="metric.label" class="metric"><image class="metric-icon" :src="metric.icon" mode="aspectFit" /><b>{{ metric.value }}</b><text>{{ metric.label }}</text></view>
        </view>

        <scroll-view class="tabs" scroll-x :show-scrollbar="false"><view class="tab-track"><button v-for="tab in tabs" :key="tab.key" :class="{ active: activeTab === tab.key }" @tap="activeTab = tab.key">{{ tab.label }}</button></view></scroll-view>

        <template v-if="activeTab === 'observations'">
          <view class="summary-card">
            <view><text>总记录数</text><b>{{ stats.observations }}</b><em>+{{ summary.monthly_new }} 本月</em></view>
            <view><text>观察物种</text><b>{{ stats.species }}</b><small>覆盖 {{ summary.kingdoms }} 个纲</small></view>
            <view class="top-record"><text>最高记录</text><view v-if="summary.highest_record"><image :src="assetUrl(summary.highest_record.image_url)" mode="aspectFill" /><span><b>{{ summary.highest_record.common_name }}</b><small>{{ formatDate(summary.highest_record.observed_at) }}</small></span></view><small v-else>暂无记录</small></view>
          </view>

          <scroll-view class="filters" scroll-x :show-scrollbar="false"><view class="filter-track"><button v-for="filter in filters" :key="filter.key" :class="{ active: category === filter.key }" @tap="category = filter.key"><i>{{ filter.symbol }}</i>{{ filter.label }} {{ filter.count }}</button><button class="sort" @tap="toggleSort">{{ newestFirst ? '最新' : '最早' }}⌄</button></view></scroll-view>

          <view class="observation-list">
            <button v-for="item in visibleObservations" :key="item.id" class="observation-row" @tap="openSpecies(item)">
              <view class="photo-wrap"><image :src="assetUrl(item.image_url)" mode="aspectFill" /><text>▧ {{ imageCount(item) }}</text></view>
              <view class="observation-copy">
                <view class="observation-name"><b>{{ item.common_name }}</b><i v-if="item.verification_status === 'confirmed'">✓</i></view>
                <em>{{ item.scientific_name }}</em>
                <text class="place">⌾ {{ item.address || '位置已模糊处理' }}</text>
                <text class="time">{{ formatDateTime(item.observed_at) }}</text>
              </view>
              <view class="row-side"><text :class="item.verification_status">{{ statusText(item.verification_status) }}</text><b>•••</b><view><span>♡ {{ item.likes_count }}</span><span>◯ {{ item.comments_count }}</span></view></view>
            </button>
          </view>

          <view class="footprint-card">
            <view class="footprint-progress"><b>探索足迹</b><text>已探索 {{ footprint.regions.length }} 个地区</text><i><b :style="{ width: `${footprint.exploration_percent}%` }" /></i><text>探索度 {{ footprint.exploration_percent }}%</text></view>
            <view class="mini-map"><i v-for="(region, index) in footprint.regions.slice(0, 6)" :key="region.name" :style="mapDot(index)" /><span>中国</span></view>
            <view class="favorite-place"><b>最常观察地</b><text>{{ footprint.favorite_region || '暂无' }}</text><small>记录 {{ footprint.regions[0]?.count || 0 }} 次</small></view>
          </view>
        </template>

        <view v-else class="tab-content-card">
          <template v-if="activeTab === 'species'"><b>物种清单</b><text>已从数据库中的 {{ stats.observations }} 条观察记录归并出 {{ stats.species }} 个物种。</text><view class="species-cloud"><span v-for="name in uniqueSpecies" :key="name">{{ name }}</span></view></template>
          <template v-else-if="activeTab === 'ecosystems'"><b>生态圈足迹</b><view v-for="region in footprint.regions" :key="region.name" class="region-row"><span>{{ region.name }}</span><text>{{ region.count }} 次记录</text></view></template>
          <template v-else-if="activeTab === 'achievements'"><b>自然贡献</b><text>累计获得 {{ stats.xp }} 积分，解锁 {{ stats.achievements }} 项勋章荣誉。</text></template>
          <template v-else><b>社区动态</b><text>已发布 {{ stats.posts }} 条公开自然观察动态。</text></template>
        </view>
      </view>

      <view class="bottom-actions safe-bottom"><button @tap="messageObserver"><i class="chat-icon"><b /></i>发消息</button><button v-if="!social.is_self" :class="{ followed: social.is_following }" @tap="toggleFollow"><span>{{ social.is_following ? '✓' : '⊕' }}</span>{{ social.is_following ? '已关注' : '关注' }}</button></view>
      <view v-if="messageOpen" class="message-overlay" @tap="messageOpen=false"><view class="message-sheet" @tap.stop>
        <i class="sheet-handle" /><view class="message-head"><b>与 {{ user.display_name }} 的私信</b><button @tap="messageOpen=false">×</button></view>
        <scroll-view class="message-list" scroll-y><view v-if="!messageItems.length" class="message-empty">还没有私信，发送一条友善的自然观察问候吧。</view><view v-for="item in messageItems" :key="item.id" :class="['message-bubble',{mine:item.sender_id!==user.id}]"><text>{{ item.content }}</text><small>{{ formatMessageTime(item.created_at) }}</small></view></scroll-view>
        <view class="message-composer"><input v-model="messageDraft" placeholder="输入私信内容" confirm-type="send" @confirm="sendMessage"/><button @tap="sendMessage">发送</button></view>
      </view></view>
    </template>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { usersApi } from '../../api/users'

const loading = ref(true)
const error = ref('')
const profile = ref(null)
const userId = ref('')
const activeTab = ref('observations')
const category = ref('all')
const newestFirst = ref(true)
const messageOpen = ref(false)
const messageItems = ref([])
const messageDraft = ref('')
const user = computed(() => profile.value.user)
const social = computed(() => profile.value.social)
const stats = computed(() => profile.value.stats)
const summary = computed(() => profile.value.summary)
const footprint = computed(() => profile.value.footprint)
const tabs = [{ key: 'observations', label: '观察记录' }, { key: 'species', label: '物种清单' }, { key: 'ecosystems', label: '生态圈' }, { key: 'achievements', label: '成就' }, { key: 'posts', label: '动态' }]
const categoryMeta = { all: ['全部', '✿'], 动物: ['动物', '♧'], 植物: ['植物', '♢'], 菌类: ['菌类', '♨'], 昆虫: ['昆虫', '♙'] }
const metricIconRoot = '/resource_user_data/icons/observer-metrics'
const metrics = computed(() => [
  { label: '观察记录', value: stats.value.observations, icon: `${metricIconRoot}/observations.png` },
  { label: '物种记录', value: stats.value.species, icon: `${metricIconRoot}/species.png` },
  { label: '生态圈', value: stats.value.ecosystems, icon: `${metricIconRoot}/ecosystems.png` },
  { label: '获得积分', value: compact(stats.value.xp), icon: `${metricIconRoot}/points.png` },
  { label: '勋章荣誉', value: stats.value.achievements, icon: `${metricIconRoot}/honors.png` },
])
const filters = computed(() => Object.entries(categoryMeta).map(([key, [label, symbol]]) => ({ key, label, symbol, count: stats.value.category_counts[key] || 0 })))
const visibleObservations = computed(() => {
  const source = category.value === 'all' ? profile.value.observations : profile.value.observations.filter(item => item.category === category.value)
  return [...source].sort((a, b) => (new Date(b.observed_at) - new Date(a.observed_at)) * (newestFirst.value ? 1 : -1))
})
const uniqueSpecies = computed(() => [...new Set(profile.value.observations.map(item => item.common_name))])

onLoad((options) => { userId.value = options?.id || ''; loadProfile() })
async function loadProfile() {
  if (!userId.value) { error.value = '缺少观察者编号'; loading.value = false; return }
  loading.value = true; error.value = ''
  try { profile.value = await usersApi.profile(userId.value) } catch (err) { error.value = err.message || '观察者档案加载失败' } finally { loading.value = false }
}
async function toggleFollow() {
  try { const result = await usersApi.follow(userId.value, !social.value.is_following); profile.value.social.is_following = result.is_following; profile.value.social.followers = result.followers_count } catch (err) { uni.showToast({ title: err.statusCode === 401 ? '登录后才能关注' : err.message, icon: 'none' }) }
}
function assetUrl(url) { return url || '/static/profile-placeholder.png' }
function compact(value) { return value >= 1000 ? `${(value / 1000).toFixed(value >= 10000 ? 0 : 1)}k` : value }
function formatDate(value) { if (!value) return ''; const d = new Date(value); return `${d.getFullYear()}.${String(d.getMonth() + 1).padStart(2, '0')}.${String(d.getDate()).padStart(2, '0')}` }
function formatDateTime(value) { const d = new Date(value); return `${formatDate(value)}　${String(d.getHours()).padStart(2, '0')}:${String(d.getMinutes()).padStart(2, '0')}` }
function statusText(status) { return ({ confirmed: '已确认', pending: '待确认', rejected: '未通过' })[status] || '待确认' }
function imageCount(item) { return Math.max(1, Math.min(8, Math.round((item.likes_count || 1) / 12))) }
function mapDot(index) { const positions = [[43,55],[55,35],[64,52],[72,29],[75,65],[48,72]]; return { left: `${positions[index][0]}%`, top: `${positions[index][1]}%` } }
function toggleSort() { newestFirst.value = !newestFirst.value }
function goBack() { const pages = getCurrentPages(); pages.length > 1 ? uni.navigateBack() : uni.reLaunch({ url: '/pages/community/index' }) }
async function messageObserver() {
  if (social.value.is_self) return uni.showToast({ title: '这是你自己的主页', icon: 'none' })
  try { const data = await usersApi.messages(userId.value); messageItems.value = data.items || []; messageOpen.value = true }
  catch (err) { uni.showToast({ title: err.statusCode === 401 ? '登录后才能发送私信' : err.message, icon: 'none' }) }
}
async function sendMessage() {
  const content = messageDraft.value.trim(); if (!content) return
  try { const item = await usersApi.sendMessage(userId.value, content); messageItems.value.push(item); messageDraft.value = '' }
  catch (err) { uni.showToast({ title: err.statusCode === 401 ? '登录后才能发送私信' : err.message, icon: 'none' }) }
}
function formatMessageTime(value) { const d = new Date(value); return `${String(d.getMonth()+1).padStart(2,'0')}-${String(d.getDate()).padStart(2,'0')} ${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}` }
function shareProfile() { uni.setClipboardData({ data: `${location.origin}/#/pages/community/profile?id=${userId.value}`, success: () => uni.showToast({ title: '主页链接已复制', icon: 'none' }) }) }
function openSpecies(item) { item.species_id && uni.navigateTo({ url: `/pages/species/detail?id=${item.species_id}` }) }
</script>

<style scoped>
.observer-page{min-height:100vh;background:#fff;color:#172019;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC",sans-serif;padding-bottom:124rpx}.state-view{min-height:100vh;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:22rpx;color:#647067}.state-view button{border:1rpx solid #376d3c;border-radius:28rpx;padding:12rpx 28rpx;color:#2e6636;background:#fff}.state-icon{width:66rpx;height:66rpx;display:grid;place-items:center;border-radius:50%;background:#eef4eb;color:#366e3d;font-size:34rpx}.loader{width:52rpx;height:52rpx;border:5rpx solid #e3ebe1;border-top-color:#397341;border-radius:50%;animation:spin .8s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}
.cover-wrap{height:314rpx;position:relative;overflow:hidden;background:#d7ddd7}.cover{width:100%;height:100%}.cover-shade{position:absolute;inset:0;background:linear-gradient(180deg,rgba(10,18,11,.2),transparent 48%,rgba(17,28,19,.2))}.hero-actions{position:absolute;left:0;right:0;top:0;padding:28rpx 30rpx 0;display:flex;justify-content:space-between}.right-actions{display:flex;gap:25rpx}.round-btn{margin:0;width:58rpx;height:58rpx;padding:0;border:0;border-radius:50%;display:flex;align-items:center;justify-content:center;background:rgba(255,255,255,.94);box-shadow:0 5rpx 18rpx rgba(15,25,17,.1)}.round-btn:after,.follow-top:after,.tabs button:after,.filters button:after,.observation-row:after,.bottom-actions button:after{border:0}.back i{width:16rpx;height:16rpx;border-left:3rpx solid #101710;border-bottom:3rpx solid #101710;transform:rotate(45deg);margin-left:6rpx}.dots{gap:4rpx}.dots i{width:5rpx;height:5rpx;background:#151915;border-radius:50%}.chat-icon{width:23rpx;height:18rpx;border:2rpx solid currentColor;border-radius:5rpx;position:relative}.chat-icon:after{content:"";position:absolute;left:4rpx;bottom:-5rpx;width:6rpx;height:6rpx;border-left:2rpx solid currentColor;transform:skewY(-35deg)}.chat-icon b,.chat-icon b:before,.chat-icon b:after{position:absolute;width:3rpx;height:3rpx;border-radius:50%;background:currentColor}.chat-icon b{left:9rpx;top:6rpx}.chat-icon b:before,.chat-icon b:after{content:"";top:0}.chat-icon b:before{left:-6rpx}.chat-icon b:after{left:6rpx}.share-icon{width:23rpx;height:22rpx;border:2rpx solid currentColor;border-left:0;border-radius:4rpx;position:relative}.share-icon:before{content:"";position:absolute;left:2rpx;top:-6rpx;width:12rpx;height:10rpx;border-left:3rpx solid currentColor;border-top:3rpx solid currentColor;transform:rotate(45deg)}
.profile-body{position:relative;margin-top:-1rpx;padding:0 30rpx;background:#fff;border-radius:8rpx 8rpx 0 0}.identity-row{min-height:100rpx;display:flex;align-items:flex-start;position:relative}.avatar-wrap{width:112rpx;height:112rpx;margin-top:-57rpx;border:4rpx solid #fff;border-radius:50%;position:relative;flex:none;box-shadow:0 5rpx 14rpx rgba(20,35,23,.12)}.avatar-wrap image{width:100%;height:100%;border-radius:50%}.avatar-wrap text{position:absolute;right:-5rpx;bottom:0;padding:4rpx 10rpx;border:2rpx solid #fff;border-radius:16rpx;background:#4d814e;color:#fff;font-size:16rpx}.identity-copy{flex:1;padding:15rpx 16rpx 0}.name-row{display:flex;align-items:center;gap:9rpx}.name-row>text{font-family:Georgia,"Songti SC",serif;font-size:30rpx;font-weight:700}.name-row i,.observation-name i{display:grid;place-items:center;width:18rpx;height:18rpx;border-radius:50%;background:#498150;color:#fff;font-size:12rpx;font-style:normal}.identity-copy>text{display:block;margin-top:5rpx;color:#5c655e;font-size:17rpx}.location{display:flex;align-items:center;gap:7rpx;margin-top:9rpx;color:#59635c;font-size:16rpx}.location i{width:11rpx;height:11rpx;border:2rpx solid #526057;border-radius:50% 50% 50% 0;transform:rotate(-45deg)}.follow-top{align-self:center;margin:12rpx 0 0;width:102rpx;height:46rpx;padding:0;border:1rpx solid #397240;border-radius:8rpx;background:#fff;color:#2f6d38;font-size:17rpx}.follow-top.followed{background:#eef4ec}.bio-row{padding:9rpx 0 22rpx 128rpx;display:flex;justify-content:space-between;gap:15rpx;color:#5d665f;font-size:16rpx}.bio-row>view{display:flex;gap:9rpx;white-space:nowrap}.bio-row i{height:17rpx;border-left:1rpx solid #d7dbd7}
.metric-card,.summary-card,.footprint-card,.tab-content-card{border:1rpx solid #edf0ec;border-radius:17rpx;background:#fff;box-shadow:0 5rpx 18rpx rgba(31,51,35,.055)}.metric-card{display:grid;grid-template-columns:repeat(5,1fr);padding:18rpx 5rpx 23rpx}.metric{min-width:0;text-align:center;border-right:1rpx solid #e8ebe8}.metric:last-child{border:0}.metric-icon{display:block;width:52rpx;height:52rpx;margin:0 auto 7rpx}.metric b{display:block;font-size:24rpx;font-weight:500}.metric text{display:block;margin-top:5rpx;font-size:15rpx;color:#303b33}
.tabs{margin:22rpx -30rpx 13rpx}.tab-track{display:flex;min-width:100%;padding:0 30rpx;border-bottom:1rpx solid #eef0ed}.tabs button{flex:1;min-width:105rpx;height:53rpx;padding:0;background:transparent;border:0;color:#5d665f;font-size:18rpx;position:relative}.tabs button.active{color:#2d7137;font-weight:600}.tabs button.active:before{content:"";position:absolute;left:34%;right:34%;bottom:-1rpx;height:3rpx;border-radius:3rpx;background:#3b7a44}
.summary-card{display:grid;grid-template-columns:1fr 1fr 1.15fr;padding:21rpx 24rpx}.summary-card>view{padding:0 18rpx;border-right:1rpx solid #e9ece9}.summary-card>view:first-child{padding-left:0}.summary-card>view:last-child{border:0;padding-right:0}.summary-card text{display:block;color:#39433c;font-size:15rpx}.summary-card b{display:inline-block;margin-top:7rpx;font-size:27rpx;font-weight:500}.summary-card em{margin-left:9rpx;color:#47844e;font-size:14rpx;font-style:normal}.summary-card small{display:block;margin-top:5rpx;color:#778078}.top-record>view{display:flex;gap:10rpx;margin-top:8rpx}.top-record image{width:55rpx;height:55rpx;border-radius:7rpx}.top-record span b,.top-record span small{display:block;font-size:14rpx;margin:2rpx 0}.top-record span small{color:#747d76;font-weight:400}
.filters{margin:19rpx -30rpx 4rpx}.filter-track{display:flex;align-items:center;gap:8rpx;min-width:max-content;padding:0 30rpx 7rpx}.filters button{height:42rpx;padding:0 17rpx;border:0;border-radius:23rpx;background:#fff;color:#4f5852;font-size:15rpx}.filters button.active{background:#eff4ed;color:#286535}.filters button i{margin-right:6rpx;font-style:normal}.filters .sort{margin-left:8rpx;border:1rpx solid #e1e5e1}
.observation-list{border-top:1rpx solid #eff1ef}.observation-row{width:100%;height:145rpx;margin:0;padding:14rpx 0;display:flex;text-align:left;border:0;border-bottom:1rpx solid #edf0ed;border-radius:0;background:#fff;line-height:1.3}.photo-wrap{width:216rpx;height:117rpx;position:relative;flex:none}.photo-wrap image{width:100%;height:100%;border-radius:9rpx}.photo-wrap text{position:absolute;right:7rpx;bottom:6rpx;padding:2rpx 7rpx;border-radius:12rpx;background:rgba(20,24,20,.62);color:#fff;font-size:12rpx}.observation-copy{flex:1;min-width:0;padding:4rpx 15rpx}.observation-name{display:flex;align-items:center;gap:7rpx}.observation-name b{font-size:18rpx}.observation-copy em{display:block;margin-top:4rpx;color:#6d746f;font-size:14rpx}.observation-copy .place,.observation-copy .time{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;margin-top:8rpx;color:#69726c;font-size:13rpx}.observation-copy .time{margin-top:3rpx}.row-side{width:97rpx;display:flex;flex-wrap:wrap;align-content:space-between;justify-content:space-between;padding:4rpx 0 7rpx}.row-side>text{padding:4rpx 9rpx;border-radius:10rpx;background:#edf4eb;color:#3d7544;font-size:12rpx}.row-side>text.pending{background:#f1f2ef;color:#777d78}.row-side>b{letter-spacing:2rpx}.row-side>view{width:100%;display:flex;justify-content:space-between;color:#58625b;font-size:13rpx}
.footprint-card{display:grid;grid-template-columns:1fr 1.05fr .85fr;margin-top:20rpx;min-height:135rpx;padding:19rpx}.footprint-progress,.favorite-place{display:flex;flex-direction:column;gap:8rpx}.footprint-progress>b,.favorite-place>b{font-size:17rpx}.footprint-progress>text,.favorite-place>text,.favorite-place small{color:#626d65;font-size:14rpx}.footprint-progress i{width:100%;height:6rpx;background:#e4e9e3;border-radius:6rpx}.footprint-progress i b{display:block;height:100%;border-radius:6rpx;background:#397442}.mini-map{margin:0 18rpx;position:relative;border-radius:8rpx;background:radial-gradient(circle at 66% 40%,#dce9dd 0 13%,transparent 14%),radial-gradient(circle at 48% 58%,#e4eee4 0 24%,transparent 25%),#f5f7f3}.mini-map span{position:absolute;left:8rpx;bottom:6rpx;color:#9baa9d;font-size:12rpx}.mini-map i{position:absolute;width:8rpx;height:8rpx;border:2rpx solid #fff;border-radius:50%;background:#3f7545;box-shadow:0 0 0 1rpx #3f7545}.favorite-place{padding-left:13rpx;border-left:1rpx solid #e8ebe8}.tab-content-card{min-height:180rpx;padding:24rpx}.tab-content-card>b{display:block;font-size:20rpx}.tab-content-card>text{display:block;margin-top:14rpx;color:#69726c;line-height:1.7}.species-cloud{display:flex;flex-wrap:wrap;gap:9rpx;margin-top:18rpx}.species-cloud span{padding:7rpx 13rpx;border-radius:16rpx;background:#eff4ed;color:#376c3d;font-size:14rpx}.region-row{display:flex;justify-content:space-between;padding:15rpx 0;border-bottom:1rpx solid #edf0ed}.region-row text{color:#6b746e}
.bottom-actions{position:fixed;z-index:90;left:16rpx;right:16rpx;bottom:0;height:88rpx;padding:11rpx 16rpx calc(11rpx + env(safe-area-inset-bottom));display:grid;grid-template-columns:.85fr 2fr;gap:14rpx;border:1rpx solid #e8ece8;border-radius:34rpx 34rpx 0 0;background:rgba(255,255,255,.97);box-shadow:0 -7rpx 24rpx rgba(30,47,33,.08)}.bottom-actions button{height:55rpx;margin:0;padding:0;border:0;display:flex;align-items:center;justify-content:center;gap:15rpx;background:#fff;color:#1e2a21;font-size:18rpx}.bottom-actions button:last-child{border-radius:29rpx;background:#39763f;color:#fff}.bottom-actions button:last-child.followed{background:#eaf2e8;color:#356b3b}.bottom-actions span{font-size:23rpx}
.message-overlay{position:fixed;z-index:180;inset:0;display:flex;align-items:flex-end;justify-content:center;background:rgba(16,27,18,.32)}.message-sheet{width:min(100%,440px);height:62vh;padding:12rpx 24rpx calc(18rpx + env(safe-area-inset-bottom));display:flex;flex-direction:column;border-radius:28rpx 28rpx 0 0;background:#fff;box-shadow:0 -12rpx 38rpx rgba(22,40,27,.14)}.sheet-handle{width:48rpx;height:6rpx;margin:0 auto 16rpx;border-radius:5rpx;background:#d8ded8}.message-head{display:flex;align-items:center;justify-content:space-between;padding-bottom:15rpx;border-bottom:1rpx solid #ebeeeb}.message-head b{font-size:20rpx}.message-head button{width:36rpx;height:36rpx;margin:0;border:0;background:transparent;font-size:29rpx}.message-list{flex:1;height:0;padding:15rpx 0}.message-empty{padding:60rpx 25rpx;color:#7b857d;text-align:center;font-size:15rpx;line-height:1.6}.message-bubble{max-width:78%;margin:10rpx auto 10rpx 0;padding:12rpx 15rpx;border-radius:5rpx 17rpx 17rpx 17rpx;background:#f0f3ef}.message-bubble.mine{margin-left:auto;margin-right:0;border-radius:17rpx 5rpx 17rpx 17rpx;color:#fff;background:#397641}.message-bubble text,.message-bubble small{display:block}.message-bubble text{font-size:16rpx;line-height:1.55}.message-bubble small{margin-top:6rpx;opacity:.7;font-size:11rpx}.message-composer{height:59rpx;display:flex;align-items:center;gap:10rpx}.message-composer input{flex:1;height:48rpx;padding:0 16rpx;border-radius:18rpx;background:#f1f4f1;font-size:16rpx}.message-composer button{width:70rpx;height:44rpx;margin:0;border:0;border-radius:20rpx;background:#397641;color:#fff;font-size:15rpx}
@media(min-width:768px){.observer-page{max-width:440px;margin:auto;box-shadow:0 0 50px rgba(28,42,30,.14)}.cover-wrap{height:315px}.profile-body{padding-left:18px;padding-right:18px}.bottom-actions{left:50%;right:auto;width:440px;transform:translateX(-50%)}}
</style>
