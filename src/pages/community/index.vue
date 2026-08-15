<template>
  <view class="community-page">
    <view class="community-header safe-top">
      <view class="heading-copy">
        <text class="page-title">社区</text>
        <text class="page-subtitle">与自然爱好者一起，观察 · 分享 · 保护地球</text>
      </view>
      <view class="header-actions">
        <button class="icon-button" aria-label="搜索" @tap="searchOpen = true"><view class="search-icon" /></button>
        <button class="icon-button" aria-label="通知" @tap="showNotifications"><view class="bell-icon"><i /></view></button>
      </view>
    </view>

    <view class="community-nav card-surface">
      <button v-for="item in navigation" :key="item.key" :class="['nav-item', { active: activeNav === item.key }]" @tap="selectNavigation(item.key)">
        <view class="nav-icon"><text>{{ item.icon }}</text></view>
        <text class="nav-label">{{ item.label }}</text>
      </button>
    </view>

    <view v-if="featuredEvent" class="campaign" @tap="openFeaturedEvent">
      <image class="campaign-art" :src="featuredEvent.cover_url" mode="aspectFill" />
      <view class="campaign-copy">
        <text class="campaign-title">{{ featuredEvent.title }}</text>
        <text class="campaign-subtitle">{{ featuredEvent.subtitle || featuredEvent.summary }}</text>
        <button class="campaign-button" @tap.stop="openFeaturedEvent">立即参与</button>
      </view>
      <view class="campaign-indicator"><i /><i /><i /></view>
    </view>

    <view v-if="activeNav === 'ranking'" class="ranking-panel card-surface">
      <view class="ranking-title-row"><text>自然观察排行榜</text><text>本周</text></view>
      <view v-for="person in ranking" :key="person.name" class="ranking-row">
        <text class="ranking-number">{{ person.rank }}</text>
        <view class="mini-avatar">{{ person.name.slice(0, 1) }}</view>
        <text class="ranking-name">{{ person.name }}</text>
        <text class="ranking-score">{{ person.score }} 次观察</text>
      </view>
    </view>

    <view class="section-heading feed-heading">
      <text>{{ activeNav === 'following' ? '关注动态' : '精选动态' }}</text>
      <button @tap="showAllPosts">查看全部 <i class="chevron" /></button>
    </view>

    <view v-if="displayPosts.length" class="feed-list">
      <view v-for="post in displayPosts" :key="post.id" class="post-card card-surface" role="link" @tap="openPost(post)">
        <view class="post-author-row">
          <view class="author-avatar" @tap.stop="openObserver(post)"><image :src="post.avatar" mode="aspectFill" /></view>
          <view class="author-copy">
            <view class="author-name-line">
              <text class="author-name">{{ post.author }}</text>
              <text class="level-badge">Lv.{{ post.level }}</text>
            </view>
            <text class="post-meta">{{ post.time }} · {{ post.location }}</text>
          </view>
          <text v-if="post.featured" class="featured-badge">精华</text>
          <button class="more-button" @tap.stop="postMenu(post)"><i /><i /><i /></button>
        </view>

        <text class="post-copy">{{ post.content }}</text>

        <view :class="['post-gallery', `gallery-${Math.min(post.images.length, 3)}`]">
          <image v-for="photo in post.images.slice(0, 3)" :key="photo" :src="photo" mode="aspectFill" @tap.stop="openPost(post)" />
        </view>

        <button v-if="post.species" class="species-pill" @tap.stop="openSpecies(post.species)">
          <i class="species-diamond" />
          <text>{{ post.species.name }} {{ post.species.scientificName }}</text>
        </button>

        <view v-if="post.tags.length" class="post-tags">
          <button v-for="tag in post.tags" :key="tag" @tap.stop="searchTag(tag)"># {{ tag }}</button>
        </view>

        <view class="post-actions">
          <button :class="{ selected: post.liked }" @tap.stop="toggleLike(post)"><view class="heart-icon" /><text>{{ post.likes }}</text></button>
          <button @tap.stop="openComments(post)"><view class="comment-icon"><i /></view><text>{{ post.comments }}</text></button>
          <button :class="{ selected: post.favorited }" @tap.stop="toggleFavorite(post)"><view class="star-icon" /><text>收藏</text></button>
          <button @tap.stop="sharePost(post)"><view class="share-icon"><i /></view><text>分享</text></button>
        </view>
      </view>
    </view>
    <view v-else class="empty-state card-surface"><text>暂时没有相关动态</text><text>关注自然观察者后，他们的新发现会出现在这里</text></view>

    <view id="topics-section" class="section-heading">
      <text>热门话题</text>
      <button @tap="selectNavigation('topics')">查看全部 <i class="chevron" /></button>
    </view>
    <scroll-view class="topic-scroll" scroll-x :show-scrollbar="false">
      <view class="topic-track">
        <button v-for="topic in topics" :key="topic.id" class="topic-card" @tap="searchTag(topic.name)">
          <image :src="topic.cover" mode="aspectFill" />
          <view class="topic-shade" />
          <view class="topic-copy"><text># {{ topic.name }}</text><text>{{ formatCount(topic.count) }} 帖子</text></view>
        </button>
      </view>
    </scroll-view>

    <view id="events-section" class="section-heading activity-heading">
      <text>推荐活动</text>
      <button @tap="selectNavigation('events')">查看全部 <i class="chevron" /></button>
    </view>
    <view v-if="featuredEvent" class="event-card" role="link" @tap="openFeaturedEvent">
      <view class="event-cover-wrap">
        <image class="event-cover" :src="featuredEvent.cover_url" mode="aspectFill" />
        <text>报名中</text>
      </view>
      <view class="event-info">
        <text class="event-title">{{ featuredEvent.title }}</text>
        <view class="event-detail"><view class="calendar-icon" /><text>{{ formatEventDate(featuredEvent) }}</text></view>
        <view class="event-detail"><view class="pin-icon"><i /></view><text>{{ featuredEvent.city }} · {{ featuredEvent.venue }}</text></view>
        <view class="event-bottom">
          <view class="attendees"><view /><view /><text>{{ eventRegistered ? '已报名' : `${featuredEvent.registrations_count}人已报名` }}</text></view>
          <button :class="{ registered: eventRegistered }" @tap.stop="registerEvent">{{ eventRegistered ? '报名成功' : '立即报名' }}</button>
        </view>
      </view>
    </view>

    <BottomTabBar current="community" />

    <view v-if="searchOpen" class="overlay" @tap="searchOpen = false">
      <view class="search-sheet" @tap.stop>
        <view class="sheet-handle" />
        <view class="search-input-wrap"><view class="search-icon" /><input v-model="searchQuery" focus placeholder="搜索动态、物种或话题" confirm-type="search" /><button @tap="searchOpen = false">取消</button></view>
        <view class="search-suggestions">
          <text>热门搜索</text>
          <view><button v-for="word in ['黑脸琵鹭', '观鸟', '湿地保护', '自然摄影']" :key="word" @tap="applySearch(word)">{{ word }}</button></view>
        </view>
      </view>
    </view>

    <view v-if="commentPost" class="overlay" @tap="closeComments">
      <view class="comment-sheet" @tap.stop>
        <view class="sheet-handle" />
        <view class="comment-title"><text>评论 {{ commentPost.comments }}</text><button @tap="closeComments">×</button></view>
        <scroll-view class="comment-list" scroll-y>
          <view v-for="comment in currentComments" :key="comment.id" class="comment-row">
            <view class="mini-avatar">{{ comment.author.slice(0, 1) }}</view>
            <view><text>{{ comment.author }}</text><text>{{ comment.content }}</text><text>{{ comment.time }}</text></view>
          </view>
          <view v-if="!currentComments.length" class="comment-empty">还没有评论，来分享第一条自然观察心得吧</view>
        </scroll-view>
        <view class="comment-composer"><input v-model="commentDraft" placeholder="友善交流，分享你的观察" confirm-type="send" @confirm="submitComment" /><button @tap="submitComment">发送</button></view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import BottomTabBar from '../../components/BottomTabBar.vue'
import { communityApi } from '../../api/community'

const navigation = [
  { key: 'discover', label: '发现', icon: '◉' },
  { key: 'following', label: '关注', icon: '♙' },
  { key: 'topics', label: '话题', icon: '#' },
  { key: 'events', label: '活动', icon: '日' },
  { key: 'ranking', label: '排行榜', icon: '♕' },
]
const activeNav = ref('discover')
const searchOpen = ref(false)
const searchQuery = ref('')
const eventRegistered = ref(false)
const commentPost = ref(null)
const commentDraft = ref('')
const currentComments = ref([])
const featuredEvent = ref(null)

const posts = ref([])
const topics = ref([])
const ranking = ref([])

const displayPosts = computed(() => {
  let source = activeNav.value === 'following' ? posts.value.filter(item => item.following) : posts.value
  const query = searchQuery.value.trim().toLowerCase()
  if (!query) return source
  return source.filter(item => [item.author, item.content, item.location, ...item.tags, item.species?.name, item.species?.scientificName].filter(Boolean).join(' ').toLowerCase().includes(query))
})

onMounted(async () => {
  try {
    const data = await communityApi.home()
    posts.value = (data?.feed?.items || []).map(normalizeApiPost)
    topics.value = (data?.topics || []).map(item => ({ id: item.id, name: item.name, count: item.posts_count, cover: item.cover_url }))
    featuredEvent.value = data?.events?.[0] || null
    ranking.value = (await communityApi.leaderboard()).slice(0, 8).map(item => ({ rank: item.rank, id: item.user_id, name: item.display_name, score: item.observations_count }))
  } catch (error) { uni.showToast({ title: error.message || '社区数据加载失败', icon: 'none' }) }
})

function normalizeApiPost(item) {
  return {
    id: item.id, userId: item.user_id, author: item.author, level: item.level || 1,
    time: relativeTime(item.created_at), location: item.location || '位置未公开', avatar: item.avatar_url,
    featured: item.is_featured, following: item.is_following, content: item.content,
    images: item.images || [],
    species: item.species?.[0] ? { name: item.species[0].name, scientificName: item.species[0].scientific_name } : null,
    tags: item.topics?.map(topic => topic.name) || [], likes: item.likes_count || 0, comments: item.comments_count || 0,
    liked: item.is_liked, favorited: item.is_favorited,
  }
}

function relativeTime(value) {
  if (!value) return '刚刚'
  const minutes = Math.max(1, Math.round((Date.now() - new Date(value).getTime()) / 60000))
  if (minutes < 60) return `${minutes}分钟前`
  if (minutes < 1440) return `${Math.floor(minutes / 60)}小时前`
  return `${Math.floor(minutes / 1440)}天前`
}

function selectNavigation(key) {
  if (key === 'discover') {
    uni.navigateTo({ url: '/pages/community/nearby' })
    return
  }
  activeNav.value = key
  if (key === 'topics') uni.pageScrollTo({ selector: '#topics-section', duration: 260 })
  if (key === 'events') {
    uni.navigateTo({ url: '/pages/community/missions' })
    return
  }
  if (key === 'following') uni.pageScrollTo({ scrollTop: 0, duration: 260 })
  if (key === 'following') refreshFollowing()
}

async function refreshFollowing() {
  try {
    const data = await communityApi.feed('following')
    if (data?.items?.length) {
      const incoming = data.items.map(normalizeApiPost)
      posts.value = [...incoming, ...posts.value.filter(item => !incoming.some(fresh => fresh.id === item.id))]
    }
  } catch (_) {}
}

function showNotifications() {
  uni.showToast({ title: '暂无新通知', icon: 'none' })
}

function showAllPosts() {
  searchQuery.value = ''
  uni.showToast({ title: activeNav.value === 'following' ? '已显示全部关注动态' : '已显示全部精选动态', icon: 'none' })
}

function joinCampaign() {
  uni.navigateTo({ url: '/pages/community/missions' })
}

function openFeaturedEvent() {
  if (featuredEvent.value) uni.navigateTo({ url: `/pages/community/event?id=${featuredEvent.value.id}` })
}

function preview(images, current) {
  uni.previewImage({ urls: images, current })
}

function openPost(post) {
  uni.navigateTo({ url: `/pages/community/post?id=${encodeURIComponent(post.id)}` })
}

function openObserver(post) {
  uni.navigateTo({ url: `/pages/community/profile?id=${encodeURIComponent(post.userId)}` })
}

function formatEventDate(event) {
  const start = new Date(event.starts_at); const end = new Date(event.ends_at)
  return `${formatDatePart(start)} ${String(start.getHours()).padStart(2, '0')}:${String(start.getMinutes()).padStart(2, '0')}-${String(end.getHours()).padStart(2, '0')}:${String(end.getMinutes()).padStart(2, '0')}`
}
function formatDatePart(date) { return `${date.getFullYear()}.${String(date.getMonth() + 1).padStart(2, '0')}.${String(date.getDate()).padStart(2, '0')}` }

function postMenu(post) {
  uni.showActionSheet({ itemList: post.following ? ['取消关注', '不感兴趣', '举报'] : ['关注作者', '不感兴趣', '举报'], success: ({ tapIndex }) => {
    if (tapIndex === 0) toggleFollow(post)
    if (tapIndex === 1) uni.showToast({ title: '将减少此类内容推荐', icon: 'none' })
    if (tapIndex === 2) uni.showToast({ title: '已收到你的反馈', icon: 'none' })
  } })
}

async function toggleFollow(post) {
  const next = !post.following
  post.following = next
  try { await communityApi.follow(post.userId, next) } catch (error) { if (error.statusCode !== 401) post.following = !next }
  uni.showToast({ title: next ? '已关注' : '已取消关注', icon: 'none' })
}

async function toggleLike(post) {
  const next = !post.liked
  post.liked = next
  post.likes = Math.max(0, post.likes + (next ? 1 : -1))
  try { await communityApi.like(post.id, next) } catch (error) { if (error.statusCode !== 401 && !post.id.startsWith('demo-')) { post.liked = !next; post.likes += next ? -1 : 1 } }
}

async function toggleFavorite(post) {
  const next = !post.favorited
  post.favorited = next
  try { await communityApi.favorite(post.id, next) } catch (error) { if (error.statusCode !== 401 && !post.id.startsWith('demo-')) post.favorited = !next }
  uni.showToast({ title: next ? '已收藏' : '已取消收藏', icon: 'none' })
}

async function sharePost(post) {
  const shareText = `${post.author}的自然观察：${post.content}`
  try { await communityApi.share(post.id, 'clipboard') } catch (_) {}
  uni.setClipboardData({ data: shareText, success: () => uni.showToast({ title: '分享内容已复制', icon: 'none' }) })
}

async function openComments(post) {
  commentPost.value = post
  currentComments.value = []
  try {
    const data = await communityApi.comments(post.id)
    if (data?.items?.length) currentComments.value = data.items.map(item => ({ ...item, time: relativeTime(item.created_at) }))
  } catch (_) {}
}

function closeComments() { commentPost.value = null; commentDraft.value = '' }

async function submitComment() {
  const content = commentDraft.value.trim()
  if (!content || !commentPost.value) return
  const local = { id: `local-${Date.now()}`, author: '我', content, time: '刚刚' }
  currentComments.value.push(local)
  commentPost.value.comments += 1
  commentDraft.value = ''
  try { await communityApi.comment(commentPost.value.id, content) } catch (_) {}
}

function openSpecies(species) { uni.showToast({ title: `${species.name} · ${species.scientificName}`, icon: 'none' }) }
function searchTag(tag) { searchQuery.value = tag; searchOpen.value = true }
function applySearch(word) { searchQuery.value = word; searchOpen.value = false; uni.pageScrollTo({ scrollTop: 520, duration: 240 }) }
function formatCount(value) { return value >= 10000 ? `${(value / 10000).toFixed(value % 10000 ? 1 : 0)}万` : value.toLocaleString() }

async function registerEvent() {
  if (eventRegistered.value) return
  if (!featuredEvent.value) return
  try { await communityApi.register(featuredEvent.value.id); eventRegistered.value = true; featuredEvent.value.registrations_count += 1; uni.showToast({ title: '报名成功，已加入行程', icon: 'success' }) }
  catch (error) { uni.showToast({ title: error.statusCode === 401 ? '登录后才能报名' : error.message, icon: 'none' }) }
}
</script>

<style lang="scss" scoped>
@import '../../styles/tokens.scss';

.community-page{min-height:100vh;padding:0 34rpx calc(130rpx + env(safe-area-inset-bottom));overflow:hidden;background:#fff;color:#17271d}.community-page button{margin:0!important;padding:0;border:0!important;border-radius:0;background:transparent!important;box-shadow:none!important;line-height:normal}.community-page button:after{display:none!important}
.community-header{min-height:166rpx;display:flex;align-items:flex-end;justify-content:space-between;padding-bottom:25rpx}.heading-copy{min-width:0}.page-title{display:block;font-family:Georgia,'Songti SC','Noto Serif SC',serif;font-size:52rpx;font-weight:600;letter-spacing:2rpx;line-height:1.12;color:#183d28}.page-subtitle{display:block;margin-top:14rpx;color:#5d6660;font-size:21rpx;letter-spacing:.4rpx}.header-actions{display:flex;gap:22rpx;padding-bottom:28rpx}.icon-button{width:42rpx;height:42rpx;display:flex;align-items:center;justify-content:center}.search-icon{position:relative;width:27rpx;height:27rpx;border:3rpx solid #101512;border-radius:50%}.search-icon:after{content:'';position:absolute;width:13rpx;height:3rpx;right:-10rpx;bottom:-5rpx;transform:rotate(48deg);border-radius:2rpx;background:#101512}.bell-icon{position:relative;width:27rpx;height:29rpx;border:3rpx solid #152018;border-top-left-radius:16rpx;border-top-right-radius:16rpx;border-bottom:0}.bell-icon:before{content:'';position:absolute;left:-6rpx;right:-6rpx;bottom:-5rpx;height:3rpx;border-radius:3rpx;background:#152018}.bell-icon:after{content:'';position:absolute;left:9rpx;bottom:-12rpx;width:7rpx;height:5rpx;border-radius:0 0 7rpx 7rpx;background:#152018}.bell-icon i{position:absolute;right:-5rpx;top:-6rpx;width:8rpx;height:8rpx;border:2rpx solid #fff;border-radius:50%;background:#c67b45}
.card-surface{border:1rpx solid rgba(33,61,40,.09);border-radius:23rpx;background:#fff;box-shadow:0 7rpx 22rpx rgba(26,53,34,.05)}
.community-nav{height:121rpx;display:grid;grid-template-columns:repeat(5,1fr);padding:14rpx 5rpx 0}.nav-item{position:relative;height:106rpx;display:flex;flex-direction:column;align-items:center;justify-content:flex-start;color:#222b25}.nav-icon{width:50rpx;height:50rpx;display:flex;align-items:center;justify-content:center;border:1rpx solid #dbe1db;border-radius:50%;font-family:Georgia,serif;font-size:29rpx;color:#294525;background:#fff}.nav-label{margin-top:11rpx;font-size:19rpx;font-weight:600}.nav-item.active{color:#204f2d}.nav-item.active:after{content:'';position:absolute;left:50%;bottom:3rpx;width:47rpx;height:5rpx;transform:translateX(-50%);border-radius:5rpx;background:#3d7444}
.campaign{position:relative;height:192rpx;margin-top:15rpx;overflow:hidden;border:1rpx solid rgba(47,65,40,.08);border-radius:23rpx;background:#faf8ef}.campaign-art{position:absolute;right:-48rpx;top:-23rpx;width:455rpx;height:238rpx}.campaign-copy{position:relative;z-index:2;width:56%;padding:31rpx 0 0 42rpx}.campaign-title{display:block;font-family:Georgia,'Songti SC','Noto Serif SC',serif;color:#245234;font-size:34rpx;font-weight:600;letter-spacing:1rpx;white-space:nowrap}.campaign-subtitle{display:block;margin-top:13rpx;color:#687069;font-size:19rpx}.campaign-button{width:99rpx;height:37rpx;margin-top:22rpx;border-radius:18rpx;color:#fff;background:#477e3e;font-size:18rpx}.campaign-indicator{position:absolute;z-index:2;left:50%;bottom:10rpx;display:flex;gap:6rpx}.campaign-indicator i{width:8rpx;height:4rpx;border-radius:4rpx;background:#d5d9d0}.campaign-indicator i:first-child{width:18rpx;background:#417745}
.ranking-panel{margin-top:15rpx;padding:21rpx 24rpx}.ranking-title-row,.ranking-row{display:flex;align-items:center}.ranking-title-row{justify-content:space-between;margin-bottom:7rpx;font-size:21rpx;font-weight:700}.ranking-title-row text:last-child{color:#67816e;font-size:17rpx;font-weight:500}.ranking-row{min-height:59rpx;border-top:1rpx solid #edf0ec}.ranking-number{width:32rpx;color:#3e7647;font-family:Georgia,serif;font-weight:700}.mini-avatar{width:39rpx;height:39rpx;display:flex;align-items:center;justify-content:center;border-radius:50%;color:#fff;background:#5d775f;font-size:17rpx}.ranking-name{flex:1;margin-left:12rpx;font-size:19rpx;font-weight:600}.ranking-score{color:#758078;font-size:16rpx}
.section-heading{height:66rpx;display:flex;align-items:flex-end;justify-content:space-between;padding-bottom:12rpx}.section-heading>text{font-size:22rpx;font-weight:700;letter-spacing:.4rpx}.section-heading button{display:flex;align-items:center;gap:8rpx;color:#4e8057;font-size:17rpx}.chevron{width:8rpx;height:8rpx;transform:rotate(-45deg);border-right:2rpx solid currentColor;border-bottom:2rpx solid currentColor}.feed-heading{height:62rpx}
.feed-list{display:flex;flex-direction:column;gap:15rpx}.post-card{padding:18rpx 19rpx 12rpx}.post-author-row{display:flex;align-items:center;min-height:45rpx}.author-avatar{width:46rpx;height:46rpx;overflow:hidden;border:1rpx solid #e4e8e3;border-radius:50%}.author-avatar image{width:100%;height:100%}.author-copy{flex:1;min-width:0;margin-left:12rpx}.author-name-line{display:flex;align-items:center;gap:8rpx}.author-name{font-size:20rpx;font-weight:700}.level-badge{padding:2rpx 8rpx;border-radius:8rpx;color:#fff;background:#5a8a5e;font-size:13rpx}.post-meta{display:block;margin-top:4rpx;color:#828983;font-size:15rpx}.featured-badge{margin-right:16rpx;padding:4rpx 11rpx;border-radius:5rpx;color:#fff;background:#77a379;font-size:14rpx}.more-button{width:30rpx;height:30rpx;display:flex;align-items:center;justify-content:space-around}.more-button i{width:4rpx;height:4rpx;border-radius:50%;background:#354038}.post-copy{display:block;margin-top:13rpx;color:#2b342e;font-size:19rpx;line-height:1.55;letter-spacing:.2rpx}.post-gallery{display:grid;gap:8rpx;height:147rpx;margin-top:12rpx}.post-gallery image{width:100%;height:100%;min-width:0;border-radius:8rpx;background:#eef2eb}.gallery-1{grid-template-columns:1fr;height:270rpx}.gallery-2{grid-template-columns:repeat(2,1fr)}.gallery-3{grid-template-columns:repeat(3,1fr)}.species-pill{height:26rpx;margin-top:10rpx;padding:0 9rpx;display:flex;align-items:center;gap:7rpx;border-radius:13rpx;color:#66756b;background:#eef3ed;font-size:13rpx}.species-diamond{width:8rpx;height:8rpx;transform:rotate(45deg);border:1rpx solid #64846c}.post-tags{display:flex;gap:22rpx;margin-top:11rpx;overflow:hidden}.post-tags button{color:#60798b;font-size:15rpx;white-space:nowrap}.post-actions{height:50rpx;margin-top:8rpx;display:grid;grid-template-columns:repeat(4,1fr);align-items:center}.post-actions button{height:43rpx;display:flex;align-items:center;justify-content:center;gap:9rpx;color:#303a33;font-size:16rpx}.post-actions button.selected{color:#397b49}.heart-icon{position:relative;width:20rpx;height:18rpx;transform:rotate(-45deg);border:2rpx solid currentColor;border-top:0;border-right:0;border-radius:2rpx}.heart-icon:before,.heart-icon:after{content:'';position:absolute;border:2rpx solid currentColor;border-radius:50%;background:#fff}.heart-icon:before{width:11rpx;height:14rpx;left:-2rpx;top:-8rpx;border-right:0}.heart-icon:after{width:14rpx;height:11rpx;right:-8rpx;bottom:-2rpx;border-top:0}.selected .heart-icon,.selected .heart-icon:before,.selected .heart-icon:after{background:#397b49}.comment-icon{position:relative;width:22rpx;height:18rpx;border:2rpx solid currentColor;border-radius:5rpx}.comment-icon:after{content:'';position:absolute;left:3rpx;bottom:-6rpx;width:6rpx;height:6rpx;transform:skewY(-30deg);border-left:2rpx solid currentColor}.comment-icon i,.comment-icon:before,.comment-icon:after{box-sizing:border-box}.comment-icon:before{content:'···';position:absolute;left:3rpx;top:-8rpx;font-size:16rpx;letter-spacing:-1rpx}.star-icon{width:21rpx;height:21rpx;clip-path:polygon(50% 0,61% 35%,98% 35%,68% 56%,79% 94%,50% 72%,21% 94%,32% 56%,2% 35%,39% 35%);background:currentColor}.star-icon:after{content:'';display:block;width:13rpx;height:13rpx;margin:4rpx;clip-path:inherit;background:#fff}.selected .star-icon:after{background:#397b49}.share-icon{position:relative;width:22rpx;height:18rpx;border:2rpx solid currentColor;border-top:0;border-radius:2rpx}.share-icon:before{content:'';position:absolute;left:9rpx;top:-10rpx;width:10rpx;height:10rpx;transform:rotate(-45deg);border-top:2rpx solid currentColor;border-right:2rpx solid currentColor}.share-icon i{position:absolute;left:10rpx;top:-10rpx;width:2rpx;height:13rpx;background:currentColor}
.empty-state{padding:42rpx 20rpx;text-align:center}.empty-state text{display:block}.empty-state text:first-child{font-size:21rpx;font-weight:700}.empty-state text:last-child{margin-top:9rpx;color:#7b847e;font-size:16rpx}
.topic-scroll{width:calc(100% + 34rpx);margin-right:-34rpx}.topic-track{display:flex;gap:10rpx;width:max-content;padding-right:34rpx}.topic-card{position:relative;width:179rpx;height:137rpx;overflow:hidden;border:1rpx solid #e5e8e3;border-radius:15rpx;text-align:left;background:#f1f3ee}.topic-card image,.topic-shade{position:absolute;inset:0;width:100%;height:100%}.topic-shade{background:linear-gradient(100deg,rgba(255,255,255,.86) 10%,rgba(255,255,255,.3) 72%,rgba(255,255,255,.05))}.topic-copy{position:relative;z-index:2;padding:17rpx 12rpx}.topic-copy text{display:block;color:#243028}.topic-copy text:first-child{font-size:18rpx;font-weight:700;white-space:nowrap}.topic-copy text:last-child{margin-top:7rpx;font-size:15rpx}.activity-heading{margin-top:8rpx}.event-card{height:128rpx;display:grid;grid-template-columns:205rpx 1fr;gap:18rpx}.event-cover-wrap{position:relative;height:117rpx;overflow:hidden;border-radius:12rpx}.event-cover{width:100%;height:100%}.event-cover-wrap>text{position:absolute;left:9rpx;top:8rpx;padding:4rpx 9rpx;border-radius:8rpx;color:#fff;background:rgba(51,104,55,.88);font-size:14rpx}.event-info{min-width:0;padding-top:4rpx}.event-title{display:block;margin-bottom:10rpx;font-size:20rpx;font-weight:700}.event-detail{height:25rpx;display:flex;align-items:center;gap:8rpx;color:#616b64;font-size:15rpx;white-space:nowrap}.calendar-icon{position:relative;width:14rpx;height:14rpx;border:1.5rpx solid currentColor;border-radius:2rpx}.calendar-icon:before{content:'';position:absolute;left:-1rpx;right:-1rpx;top:3rpx;border-top:1.5rpx solid currentColor}.pin-icon{position:relative;width:13rpx;height:16rpx;border:1.5rpx solid currentColor;border-radius:9rpx 9rpx 10rpx 10rpx;clip-path:polygon(0 0,100% 0,100% 70%,50% 100%,0 70%)}.pin-icon i{position:absolute;left:4rpx;top:4rpx;width:3rpx;height:3rpx;border-radius:50%;background:currentColor}.event-bottom{display:flex;align-items:center;justify-content:space-between;margin-top:5rpx}.attendees{display:flex;align-items:center}.attendees view{width:19rpx;height:19rpx;border:2rpx solid #fff;border-radius:50%;background:linear-gradient(135deg,#455946,#bca98d)}.attendees view+view{margin-left:-5rpx;background:linear-gradient(135deg,#8c6955,#384a3a)}.attendees text{margin-left:6rpx;color:#707971;font-size:14rpx}.event-bottom button{width:89rpx;height:35rpx;border:1rpx solid #47794d;border-radius:8rpx;color:#3f7547;font-size:16rpx}.event-bottom button.registered{color:#fff;background:#47794d}
.overlay{position:fixed;z-index:180;inset:0;display:flex;align-items:flex-end;background:rgba(17,29,20,.32)}.search-sheet,.comment-sheet{width:100%;border-radius:28rpx 28rpx 0 0;background:#fff;box-shadow:0 -12rpx 45rpx rgba(20,41,25,.15)}.search-sheet{min-height:430rpx;padding:13rpx 28rpx 45rpx}.sheet-handle{width:50rpx;height:5rpx;margin:0 auto 25rpx;border-radius:5rpx;background:#d9ded9}.search-input-wrap{height:66rpx;display:flex;align-items:center;gap:15rpx;padding:0 18rpx;border-radius:18rpx;background:#f0f3ef}.search-input-wrap .search-icon{width:20rpx;height:20rpx;border-width:2rpx}.search-input-wrap input{flex:1;height:60rpx;font-size:19rpx}.search-input-wrap button{font-size:17rpx;color:#47794d}.search-suggestions>text{display:block;margin:28rpx 0 14rpx;font-size:19rpx;font-weight:700}.search-suggestions>view{display:flex;flex-wrap:wrap;gap:11rpx}.search-suggestions button{padding:10rpx 17rpx;border-radius:18rpx;color:#55705c;background:#eef3ed;font-size:16rpx}.comment-sheet{height:66vh;padding:13rpx 25rpx calc(20rpx + env(safe-area-inset-bottom));display:flex;flex-direction:column}.comment-title{display:flex;justify-content:center;align-items:center;position:relative;font-size:21rpx;font-weight:700}.comment-title button{position:absolute;right:3rpx;color:#7b837e;font-size:30rpx}.comment-list{flex:1;height:0;margin-top:17rpx}.comment-row{display:flex;gap:12rpx;padding:15rpx 0;border-top:1rpx solid #edf0ed}.comment-row>view:last-child{flex:1}.comment-row text{display:block}.comment-row text:first-child{font-size:17rpx;font-weight:700}.comment-row text:nth-child(2){margin-top:5rpx;font-size:17rpx;line-height:1.5}.comment-row text:last-child{margin-top:5rpx;color:#929993;font-size:13rpx}.comment-empty{padding:70rpx 20rpx;text-align:center;color:#8a928c;font-size:17rpx}.comment-composer{height:61rpx;display:flex;align-items:center;gap:10rpx}.comment-composer input{flex:1;height:52rpx;padding:0 17rpx;border-radius:20rpx;background:#f0f3ef;font-size:17rpx}.comment-composer button{width:65rpx;height:45rpx;border-radius:19rpx;color:#fff;background:#47794d;font-size:16rpx}
.community-page .campaign-button{margin-top:22rpx!important;border-radius:18rpx!important;color:#fff;background:#477e3e!important}.community-page .event-bottom button{border:1rpx solid #47794d!important;border-radius:8rpx!important}.community-page .event-bottom button.registered{color:#fff;background:#47794d!important}.community-page .comment-composer button{border-radius:19rpx!important;color:#fff;background:#47794d!important}.community-page .level-badge,.community-page .featured-badge,.community-page .species-pill{border-radius:8rpx!important}.community-page .species-pill{border-radius:13rpx!important}.community-page .search-suggestions button{border-radius:18rpx!important;background:#eef3ed!important}
/* #ifdef H5 */
@media(min-width:700px){.overlay{left:50%;right:auto;width:440px;transform:translateX(-50%)}}
/* #endif */
</style>
