<template>
  <view class="observation-detail">
    <view v-if="loading" class="detail-skeleton" aria-label="正在加载观察记录">
      <view class="skeleton-hero" />
      <view class="skeleton-sheet"><i /><i /><i /><i /></view>
    </view>

    <template v-else-if="detail">
      <view class="observation-hero">
        <swiper class="photo-swiper" :current="activePhoto" :circular="detail.photos.length > 1" @change="changePhoto">
          <swiper-item v-for="(photo, index) in detail.photos" :key="`${photo}-${index}`">
            <image class="hero-photo" :src="photo" mode="aspectFill" @tap="previewPhotos(index)" />
          </swiper-item>
        </swiper>
        <view class="hero-scrim" />
        <button class="round-control back-control" aria-label="返回社区" @tap="goBack"><i /></button>
        <button class="round-control more-control" aria-label="更多操作" @tap="openMore"><i /><i /><i /></button>
        <text class="photo-counter">{{ activePhoto + 1 }}/{{ detail.photoCount }}</text>
      </view>

      <view class="detail-sheet">
        <view class="page-indicators" aria-hidden="true">
          <i v-for="index in 4" :key="index" :class="{ active: index === Math.min(activePhoto + 1, 4) }" />
        </view>

        <view class="species-summary">
          <view class="species-main">
            <view class="name-line"><text class="species-name">{{ detail.species.name }}</text><view class="verified-mark"><i /></view></view>
            <view class="latin-line"><text>{{ detail.species.englishName }}</text><text>{{ detail.species.scientificName }}</text></view>
            <view class="trait-list"><text v-for="trait in detail.species.traits" :key="trait">{{ trait }}</text></view>
          </view>
          <view class="conservation-block">
            <view><text>{{ detail.species.status }}</text><text>{{ detail.species.statusText }}</text></view>
            <text>IUCN 保护等级</text>
          </view>
        </view>

        <view class="observer-row">
          <button class="observer-identity" @tap="openObserver">
            <image :src="detail.observer.avatar" mode="aspectFill" />
            <view><view><text>{{ detail.observer.name }}</text><text>Lv.{{ detail.observer.level }}</text></view><text>自然观察者 · {{ detail.observer.records }} 次记录</text></view>
          </button>
          <button :class="['follow-button', { active: following }]" @tap="toggleFollow"><i>{{ following ? '✓' : '+' }}</i>{{ following ? '已关注' : '关注' }}</button>
        </view>

        <view class="meta-card soft-card">
          <view class="meta-row">
            <view><i class="pin-icon"><b /></i><text>{{ detail.location }}</text></view>
            <view><i class="calendar-icon" /><text>{{ detail.date }}</text></view>
            <view><i class="clock-icon"><b /></i><text>{{ detail.time }}</text></view>
            <view><i class="weather-icon" /><text>{{ detail.weather }}</text></view>
          </view>
          <button class="privacy-row" @tap="showPrivacy"><i class="shield-icon">✓</i><text>{{ detail.locationNotice }}</text><b /></button>
        </view>

        <view class="record-card soft-card">
          <view class="section-row"><text>观察记录</text><button @tap="recordExpanded = !recordExpanded">{{ recordExpanded ? '收起' : '展开' }}<i :class="{ expanded: recordExpanded }" /></button></view>
          <text :class="['record-copy', { expanded: recordExpanded }]">{{ detail.notes }}</text>
          <view class="topic-list"><text v-for="topic in detail.topics" :key="topic"># {{ topic }}</text></view>
        </view>

        <view class="information-grid">
          <view class="info-card species-card soft-card">
            <view class="section-row compact"><text>物种信息</text><button @tap="openSpecies">查看图鉴<i /></button></view>
            <view class="species-facts">
              <image :src="detail.species.illustration" mode="aspectFit" />
              <view><text><b>分布：</b>{{ detail.species.distribution }}</text><text><b>栖息地：</b>{{ detail.species.habitat }}</text><text><b>食性：</b>{{ detail.species.diet }}</text><text><b>寿命：</b>{{ detail.species.lifespan }}</text></view>
            </view>
            <button class="outline-button" @tap="openSpecies"><i class="book-icon" />查看完整物种图鉴</button>
          </view>

          <view class="info-card ecosystem-card soft-card">
            <view class="section-row compact"><text>所在生态圈</text><button @tap="openEcosystem">查看生态圈<i /></button></view>
            <view class="ecosystem-body">
              <image :src="detail.ecosystem.image" mode="aspectFill" />
              <view><text>{{ detail.ecosystem.name }}</text><text>{{ detail.ecosystem.speciesCount }} 种已记录物种</text><text>我的探索度&nbsp; {{ detail.ecosystem.progress }}%</text><view class="progress-line"><i :style="{ width: `${detail.ecosystem.progress}%` }" /></view></view>
            </view>
            <view class="observer-stack"><image v-for="(avatar, index) in detail.ecosystem.observers" :key="index" :src="avatar" mode="aspectFill" /><text>+{{ detail.ecosystem.moreObservers }}</text></view>
          </view>

          <view class="info-card map-card soft-card">
            <view class="section-row compact"><text>观察位置</text></view>
            <view class="mini-map" role="button" aria-label="查看观察位置" @tap="openMap">
              <MapCanvas class="mini-map-canvas" :center="detail.locationPoint" :radius-meters="detail.locationRadiusMeters" :zoom="13" :interactive="false" :show-location="false">
                <i class="road road-a" /><i class="road road-b" /><i class="road road-c" />
                <view class="map-marker"><i /></view>
              </MapCanvas>
            </view>
            <view class="map-caption"><view><text>位置精度：约 {{ detail.locationAccuracy }}</text><text>敏感物种位置已模糊</text></view><button aria-label="展开地图" @tap="openMap"><i /></button></view>
          </view>

          <view class="info-card confirmation-card soft-card">
            <view class="section-row compact"><text>社区确认</text><button @tap="showConfirmations">查看全部<i /></button></view>
            <view class="confirmation-vote">
              <view class="confirm-check">✓</view>
              <view><text>{{ detail.confirmation.votes }} 位观察者同意此鉴定</text><view class="confirm-avatars"><image v-for="(avatar, index) in detail.confirmation.avatars" :key="index" :src="avatar" mode="aspectFill" /><text>+{{ detail.confirmation.more }}</text></view></view>
            </view>
            <view class="identification-flow">
              <view><text>AI 初始识别</text><text>{{ detail.species.name }} <b>{{ detail.confirmation.confidence }}%</b></text></view>
              <text class="flow-arrow">→</text>
              <view><text>最终鉴定</text><text>{{ detail.species.name }} <i class="tiny-verified">✓</i></text></view>
            </view>
          </view>
        </view>
      </view>

      <view class="detail-actions safe-bottom">
        <button :class="{ active: liked }" @tap="toggleLike"><i class="heart-icon" /><text>{{ likes }}</text></button>
        <button @tap="openComments"><i class="comment-icon"><b /></i><text>{{ comments }}</text></button>
        <button :class="{ active: favorited }" @tap="toggleFavorite"><i class="star-icon" /><text>{{ favorited ? '已收藏' : '收藏' }}</text></button>
        <button @tap="sharePost"><i class="share-icon"><b /></i><text>分享</text></button>
      </view>

      <view v-if="commentsOpen" class="comments-overlay" @tap="commentsOpen = false">
        <view class="comments-sheet" @tap.stop>
          <view class="sheet-handle" />
          <view class="comments-title"><text>观察讨论 {{ comments }}</text><button @tap="commentsOpen = false">×</button></view>
          <scroll-view class="comments-list" scroll-y>
            <view v-for="item in commentItems" :key="item.id" class="comment-row"><image :src="item.avatar || detail.observer.avatar" mode="aspectFill" /><view><text>{{ item.author }}</text><text>{{ item.content }}</text><text>{{ item.time }}</text></view></view>
            <view v-if="!commentItems.length" class="comment-empty">还没有讨论，分享你的观察判断吧</view>
          </scroll-view>
          <view class="comment-composer"><input v-model="commentDraft" placeholder="友善交流，补充观察线索" confirm-type="send" @confirm="submitComment" /><button @tap="submitComment">发送</button></view>
        </view>
      </view>
    </template>
    <view v-else class="detail-skeleton"><view class="skeleton-sheet"><i /><text>观察记录加载失败，请返回后重试</text></view></view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { communityApi } from '../../api/community'
import MapCanvas from '../../components/MapCanvas.vue'
import { COORDINATE_SYSTEM, mapService } from '../../services/map'
import sealHero from '../../assets/home/explore-seal-hero-v2.png'
import sealIllustration from '../../assets/animals/phoca _largha.png'
import kingfisher01 from '../../assets/community/kingfisher-01.jpg'
import kingfisher02 from '../../assets/community/kingfisher-02.jpg'
import kingfisher03 from '../../assets/community/kingfisher-03.jpg'
import deer01 from '../../assets/community/deer-01.png'
import deer02 from '../../assets/community/deer-02.png'
import deer03 from '../../assets/community/deer-03.png'
import observerAvatar from '../../assets/community/wetland-birdwatching.png'
import spoonbillPhoto from '../../assets/community/nearby/black-faced-spoonbill.webp'
import mushroomPhoto from '../../assets/community/nearby/termitomyces.webp'
import flowerPhoto from '../../assets/community/nearby/marsh-marigold.webp'
import sandpiperPhoto from '../../assets/community/nearby/common-sandpiper.webp'

const loading = ref(true)
const postId = ref('')
const activePhoto = ref(0)
const following = ref(false)
const liked = ref(false)
const favorited = ref(false)
const likes = ref(0)
const comments = ref(0)
const recordExpanded = ref(false)
const commentsOpen = ref(false)
const commentDraft = ref('')
const commentItems = ref([])
const detail = ref(null)

onLoad(async options => {
  postId.value = options?.id || ''
  if (!postId.value) return uni.showToast({ title: '缺少动态编号', icon: 'none' })
  await loadPost(postId.value)
  if (!detail.value) return
  liked.value = Boolean(detail.value.liked)
  favorited.value = Boolean(detail.value.favorited)
  following.value = Boolean(detail.value.following)
  likes.value = detail.value.likes
  comments.value = detail.value.comments
})

function createSealDetail() {
  return {
    photos: [sealHero], photoCount: 8, likes: 128, comments: 24, liked: false, favorited: false, following: false,
    location: '大连市 · 辽东湾海岸', date: '2026.08.12', time: '07:42', weather: '23°C 晴', locationAccuracy: '1 km',
    locationPoint: mapService.createPoint(39.02, 121.73, COORDINATE_SYSTEM.WGS84), locationRadiusMeters: 1000,
    locationNotice: '该位置精度已模糊处理，保护生物及栖息地隐私',
    notes: '清晨退潮时在近岸礁石区域观察到一只成年斑海豹，短暂停留后重新进入海中。身体状态良好，警觉性较高。',
    topics: ['海岸生态', '海洋哺乳动物', '潮间带', '退潮观察'],
    observer: { id: 'demo-naturalist', name: '林野', level: 6, records: 128, avatar: observerAvatar },
    species: { id: 'phoca-largha', name: '斑海豹', englishName: 'Spotted Seal', scientificName: 'Phoca largha', status: 'LC', statusText: '无危', traits: ['哺乳纲', '食肉目', '海豹科'], illustration: sealIllustration, distribution: '北太平洋沿岸', habitat: '海岸 / 浅海', diet: '肉食性', lifespan: '20-30 年' },
    ecosystem: { name: '海岸潮间带生态圈', speciesCount: 128, progress: 42, image: sealHero, observers: [observerAvatar, observerAvatar, observerAvatar, observerAvatar], moreObservers: 36 },
    confirmation: { votes: 12, confidence: 96, avatars: [observerAvatar, observerAvatar, observerAvatar, observerAvatar, observerAvatar], more: 8 },
  }
}

function createKingfisherDetail() {
  const data = createSealDetail()
  return { ...data, photos: [kingfisher01, kingfisher02, kingfisher03], photoCount: 3, location: '杭州市 · 西湖湿地', date: '2026.08.14', time: '09:18', weather: '27°C 晴', notes: '今天在西湖边发现一只翠鸟，停在柳枝上观察水面，随后快速入水捕食。羽色清晰，活动状态良好。', topics: ['每日观察', '鸟类观察', '西湖湿地'], observer: { id: 'demo-naturalist', name: '自然观察家', level: 8, records: 156, avatar: observerAvatar }, species: { id: 'alcedo-atthis', name: '翠鸟', englishName: 'Common Kingfisher', scientificName: 'Alcedo atthis', status: 'LC', statusText: '无危', traits: ['鸟纲', '佛法僧目', '翠鸟科'], illustration: kingfisher01, distribution: '欧亚大陆水域', habitat: '河流 / 湖泊', diet: '鱼食性', lifespan: '6-10 年' }, ecosystem: { ...data.ecosystem, name: '城市淡水湿地生态圈', speciesCount: 86, progress: 48, image: kingfisher03 } }
}

function createDeerDetail() {
  const data = createSealDetail()
  return { ...data, photos: [deer01, deer02, deer03], photoCount: 3, likes: 86, comments: 14, location: '丽江市 · 玉龙雪山山麓', date: '2026.08.14', time: '06:26', weather: '16°C 多云', notes: '在山麓森林边缘观察到梅花鹿群安静觅食。保持距离记录后离开，未对鹿群活动造成干扰。', topics: ['山地森林', '哺乳动物', '无干扰观察'], observer: { id: 'demo-hiker', name: '山野行者', level: 6, records: 94, avatar: observerAvatar }, species: { id: 'cervus-nippon', name: '梅花鹿', englishName: 'Sika Deer', scientificName: 'Cervus nippon', status: 'LC', statusText: '无危', traits: ['哺乳纲', '偶蹄目', '鹿科'], illustration: deer02, distribution: '东亚森林地区', habitat: '森林 / 草甸', diet: '植食性', lifespan: '15-18 年' }, ecosystem: { ...data.ecosystem, name: '山地森林生态圈', speciesCount: 78, progress: 35, image: deer03 } }
}

function createNearbyDetail(options) {
  const data = createSealDetail()
  return {
    ...data,
    photos: [options.photo], photoCount: 1, likes: options.likes, comments: options.comments,
    location: options.location, date: '2026.08.14', time: options.time, weather: '24°C 晴',
    notes: options.notes, topics: options.topics,
    observer: { id: `demo-${options.observerName}`, name: options.observerName, level: 6, records: 86, avatar: observerAvatar },
    species: {
      id: options.speciesId, name: options.name, englishName: options.englishName, scientificName: options.scientificName,
      status: options.status, statusText: options.statusText, traits: options.traits, illustration: options.photo,
      distribution: options.distribution, habitat: options.habitat, diet: options.diet, lifespan: options.lifespan,
    },
    ecosystem: { ...data.ecosystem, name: options.ecosystemName, image: options.photo },
  }
}

async function loadPost(id) {
  loading.value = true
  try {
    const post = await communityApi.post(id)
    detail.value = normalizePostDetail(post)
  } catch (error) {
    uni.showToast({ title: error.message || '观察记录加载失败', icon: 'none' })
  } finally {
    loading.value = false
  }
}

function normalizePostDetail(post) {
  const species = post.species?.[0] || {}
  const observation = post.detail?.observation || {}
  const speciesDetail = post.detail?.species || {}
  const created = post.created_at ? new Date(post.created_at) : new Date()
  const photos = post.images || []
  const point = mapService.createPoint(Number(observation.latitude || 39.02), Number(observation.longitude || 121.73), COORDINATE_SYSTEM.WGS84)
  return {
    photos, photoCount: photos.length,
    likes: post.likes_count || 0,
    comments: post.comments_count || 0,
    liked: post.is_liked,
    favorited: post.is_favorited,
    following: post.is_following,
    location: post.location || observation.address || '位置未公开',
    date: `${created.getFullYear()}.${String(created.getMonth() + 1).padStart(2, '0')}.${String(created.getDate()).padStart(2, '0')}`,
    time: `${String(created.getHours()).padStart(2, '0')}:${String(created.getMinutes()).padStart(2, '0')}`,
    weather: observation.temperature != null ? `${observation.temperature}°C ${observation.weather || ''}`.trim() : observation.weather || '天气未记录',
    locationAccuracy: observation.horizontal_accuracy_m ? `${Math.ceil(observation.horizontal_accuracy_m)} m` : '未记录',
    locationPoint: point, locationRadiusMeters: Number(observation.horizontal_accuracy_m || 1000),
    locationNotice: '该位置精度已模糊处理，保护生物及栖息地隐私',
    notes: observation.notes || post.content || '',
    topics: post.topics?.map(item => item.name) || [],
    observer: { id: post.user_id, name: post.author || '自然观察者', level: post.level || 1, records: post.detail?.observer?.records || 0, avatar: post.avatar_url },
    species: { id: species.id, name: species.name || observation.identified_species_name || '待鉴定物种', englishName: speciesDetail.common_name || '', scientificName: species.scientific_name || '', status: speciesDetail.conservation_status || 'NE', statusText: speciesDetail.conservation_status_text || '未评估', traits: speciesDetail.traits || [], illustration: speciesDetail.image_url || photos[0], distribution: speciesDetail.geographic_range || '待补充', habitat: speciesDetail.habitat || '待补充', diet: speciesDetail.diet || '待补充', lifespan: speciesDetail.lifespan || '待补充' },
    ecosystem: { name: `${(post.location || observation.address || '当前区域').split('·')[0]}生态圈`, speciesCount: 0, progress: 0, image: photos[0], observers: [], moreObservers: 0 },
    confirmation: { votes: post.comments_count || 0, confidence: Math.round((observation.confidence_score || 0) * 100), avatars: [], more: 0 },
  }
}

function changePhoto(event) { activePhoto.value = event.detail.current }
function previewPhotos(index) { uni.previewImage({ urls: detail.value.photos, current: index }) }
function goBack() {
  const returnToCommunity = () => uni.switchTab({ url: '/pages/community/index' })
  if (getCurrentPages().length > 1) uni.navigateBack({ delta: 1, fail: returnToCommunity })
  else returnToCommunity()
}
function openMore() { uni.showActionSheet({ itemList: ['举报内容', '减少此类推荐', '复制观察链接'], success: ({ tapIndex }) => { if (tapIndex === 2) sharePost(); else uni.showToast({ title: tapIndex === 0 ? '已收到你的反馈' : '将减少此类内容推荐', icon: 'none' }) } }) }
function showPrivacy() { uni.showModal({ title: '位置隐私保护', content: '公开页面仅展示模糊位置。精确坐标受权限保护，敏感物种默认隐藏栖息点。', showCancel: false }) }
function openObserver() { uni.navigateTo({ url: `/pages/community/profile?id=${encodeURIComponent(detail.value.observer.id)}` }) }
function openSpecies() { uni.navigateTo({ url: `/pages/species/detail?id=${encodeURIComponent(detail.value.species.id || detail.value.species.name)}` }) }
function openEcosystem() { uni.showToast({ title: `${detail.value.ecosystem.name}详情将在后续接入`, icon: 'none' }) }
function openMap() {
  const point = detail.value.locationPoint
  uni.navigateTo({ url: `/pages/map/index?lat=${point.latitude}&lng=${point.longitude}&name=${encodeURIComponent(detail.value.location)}&radius=${detail.value.locationRadiusMeters}` })
}
function showConfirmations() { uni.showToast({ title: `${detail.value.confirmation.votes} 位观察者已参与鉴定`, icon: 'none' }) }

async function toggleFollow() {
  following.value = !following.value
  try { await communityApi.follow(detail.value.observer.id, following.value) } catch (error) { if (error.statusCode !== 401) following.value = !following.value }
  uni.showToast({ title: following.value ? '已关注观察者' : '已取消关注', icon: 'none' })
}

async function toggleLike() {
  const next = !liked.value
  liked.value = next
  likes.value = Math.max(0, likes.value + (next ? 1 : -1))
  try { await communityApi.like(postId.value, next) } catch (error) { if (error.statusCode !== 401) { liked.value = !next; likes.value += next ? -1 : 1 } }
}

async function toggleFavorite() {
  const next = !favorited.value
  favorited.value = next
  try { await communityApi.favorite(postId.value, next) } catch (error) { if (error.statusCode !== 401) favorited.value = !next }
  uni.showToast({ title: favorited.value ? '已收藏' : '已取消收藏', icon: 'none' })
}

async function openComments() {
  commentsOpen.value = true
  commentItems.value = []
  try { const data = await communityApi.comments(postId.value); commentItems.value = data.items?.map(item => ({ ...item, avatar: item.avatar_url, time: '近期' })) || [] } catch (_) {}
}

async function submitComment() {
  const content = commentDraft.value.trim()
  if (!content) return
  commentItems.value.push({ id: `local-${Date.now()}`, author: '我', content, time: '刚刚', avatar: detail.value.observer.avatar })
  comments.value += 1
  commentDraft.value = ''
  try { await communityApi.comment(postId.value, content) } catch (_) {}
}

async function sharePost() {
  try { await communityApi.share(postId.value, 'clipboard') } catch (_) {}
  const text = `${detail.value.observer.name}记录的${detail.value.species.name}观察：${detail.value.notes}`
  uni.setClipboardData({ data: text, success: () => uni.showToast({ title: '观察记录已复制', icon: 'none' }) })
}
</script>

<style lang="scss" scoped>
@import '../../styles/tokens.scss';

.observation-detail{min-height:100vh;padding-bottom:calc(102rpx + env(safe-area-inset-bottom));background:#f8faf8;color:#18231c}.observation-detail button{margin:0!important;padding:0;border:0;background:transparent;box-shadow:none;line-height:normal}.observation-detail button:after{display:none!important}
.observation-hero{position:relative;height:410rpx;overflow:hidden;background:#dce5df}.photo-swiper,.hero-photo{width:100%;height:100%}.hero-scrim{position:absolute;inset:0;pointer-events:none;background:linear-gradient(180deg,rgba(13,25,18,.18),transparent 28%,transparent 76%,rgba(12,21,15,.08))}.round-control{position:absolute;z-index:3;top:calc(28rpx + env(safe-area-inset-top));width:56rpx;height:56rpx;display:flex;align-items:center;justify-content:center;border-radius:50%!important;background:rgba(255,255,255,.94)!important;box-shadow:0 6rpx 20rpx rgba(18,32,22,.13)!important}.back-control{left:29rpx}.back-control i{width:15rpx;height:15rpx;transform:rotate(45deg);border-left:3rpx solid #172018;border-bottom:3rpx solid #172018}.more-control{right:29rpx;gap:5rpx}.more-control i{width:4rpx;height:4rpx;border-radius:50%;background:#172018}.photo-counter{position:absolute;right:24rpx;bottom:17rpx;padding:5rpx 12rpx;border-radius:15rpx;color:#fff;background:rgba(15,20,17,.68);font-size:17rpx}
.detail-sheet{position:relative;z-index:2;margin-top:-2rpx;padding:0 32rpx 35rpx;border-radius:30rpx 30rpx 0 0;background:#fff}.page-indicators{height:44rpx;display:flex;align-items:center;justify-content:center;gap:10rpx}.page-indicators i{width:17rpx;height:5rpx;border-radius:5rpx;background:#dfe2df}.page-indicators i.active{background:#417348}
.species-summary{display:flex;justify-content:space-between;padding:1rpx 4rpx 20rpx}.species-main{min-width:0}.name-line{display:flex;align-items:center;gap:12rpx}.species-name{font-family:Georgia,'Songti SC','Noto Serif SC',serif;font-size:43rpx;font-weight:700;letter-spacing:1rpx}.verified-mark{width:24rpx;height:24rpx;display:flex;align-items:center;justify-content:center;border-radius:50%;background:#47784e}.verified-mark i{width:8rpx;height:5rpx;transform:rotate(-45deg);border-left:2rpx solid #fff;border-bottom:2rpx solid #fff}.latin-line{display:flex;gap:25rpx;margin-top:12rpx;color:#222d26;font-size:19rpx}.latin-line text:last-child{color:#707872;font-family:Georgia,serif;font-style:italic}.trait-list{display:flex;gap:10rpx;margin-top:15rpx}.trait-list text{padding:7rpx 12rpx;border-radius:10rpx;background:#f1f3f1;color:#4a534d;font-size:14rpx}.conservation-block{align-self:center;text-align:right}.conservation-block>view{display:flex;align-items:center;justify-content:flex-end;gap:9rpx}.conservation-block>view text:first-child{padding:5rpx 12rpx;border-radius:8rpx;color:#fff;background:#527c50;font-size:17rpx}.conservation-block>view text:last-child{font-size:18rpx;font-weight:700}.conservation-block>text{display:block;margin-top:7rpx;color:#8a918c;font-size:13rpx}
.observer-row{min-height:92rpx;border-top:1rpx solid #e7ebe7;display:flex;align-items:center;justify-content:space-between}.observer-identity{min-width:0;display:flex!important;align-items:center;text-align:left}.observer-identity>image{width:50rpx;height:50rpx;flex:none;border-radius:50%;background:#dce4dc}.observer-identity>view{margin-left:13rpx}.observer-identity>view>view{display:flex;align-items:center;gap:9rpx}.observer-identity>view>view text:first-child{font-size:20rpx;font-weight:700}.observer-identity>view>view text:last-child{padding:3rpx 8rpx;border-radius:7rpx;color:#fff;background:#54815a;font-size:13rpx}.observer-identity>view>text{display:block;margin-top:5rpx;color:#737c75;font-size:15rpx}.follow-button{width:109rpx;height:45rpx;display:flex!important;align-items:center;justify-content:center;gap:10rpx;border:1rpx solid #48784d!important;border-radius:11rpx!important;color:#416f46;font-size:18rpx}.follow-button i{font-size:25rpx;font-style:normal;font-weight:300}.follow-button.active{color:#fff;background:#47784e!important}
.soft-card{border:1rpx solid rgba(40,70,49,.07);border-radius:18rpx;background:#fff;box-shadow:0 6rpx 19rpx rgba(31,54,37,.045)}.meta-card{padding:15rpx 12rpx 12rpx}.meta-row{display:grid;grid-template-columns:1.55fr 1.05fr .8fr .8fr;align-items:center}.meta-row>view{height:29rpx;min-width:0;display:flex;align-items:center;gap:9rpx;padding:0 7rpx;border-right:1rpx solid #e6e9e6;color:#303a33}.meta-row>view:last-child{border-right:0}.meta-row text{overflow:hidden;font-size:15rpx;text-overflow:ellipsis;white-space:nowrap}.pin-icon{position:relative;width:16rpx;height:20rpx;border:2rpx solid currentColor;border-radius:11rpx 11rpx 12rpx 12rpx;clip-path:polygon(0 0,100% 0,100% 68%,50% 100%,0 68%)}.pin-icon b{position:absolute;left:5rpx;top:5rpx;width:4rpx;height:4rpx;border-radius:50%;background:currentColor}.calendar-icon{position:relative;width:17rpx;height:17rpx;border:2rpx solid currentColor;border-radius:3rpx}.calendar-icon:before{content:'';position:absolute;left:-2rpx;right:-2rpx;top:4rpx;border-top:2rpx solid currentColor}.clock-icon{position:relative;width:18rpx;height:18rpx;border:2rpx solid currentColor;border-radius:50%}.clock-icon:before,.clock-icon b{content:'';position:absolute;left:7rpx;top:4rpx;width:2rpx;height:6rpx;transform-origin:bottom;background:currentColor}.clock-icon b{height:5rpx;transform:rotate(-48deg)}.weather-icon{position:relative;width:20rpx;height:12rpx;margin-top:5rpx;border:2rpx solid currentColor;border-radius:12rpx}.weather-icon:before{content:'';position:absolute;left:3rpx;top:-9rpx;width:9rpx;height:9rpx;border:2rpx solid currentColor;border-radius:50%;background:#fff}.privacy-row{width:100%;height:41rpx;margin-top:10rpx!important;padding:0 12rpx!important;display:flex!important;align-items:center;border-radius:10rpx!important;color:#55705d;background:#f2f5f1!important;text-align:left}.privacy-row .shield-icon{width:18rpx;height:21rpx;display:flex;align-items:center;justify-content:center;clip-path:polygon(50% 0,95% 17%,89% 68%,50% 100%,11% 68%,5% 17%);color:#fff;background:#597d61;font-size:11rpx;font-style:normal}.privacy-row text{flex:1;margin-left:10rpx;font-size:14rpx}.privacy-row b{width:8rpx;height:8rpx;transform:rotate(-45deg);border-right:2rpx solid currentColor;border-bottom:2rpx solid currentColor}
.record-card{margin-top:14rpx;padding:16rpx 18rpx}.section-row{display:flex;align-items:center;justify-content:space-between}.section-row>text{font-size:20rpx;font-weight:700}.section-row button{display:flex;align-items:center;gap:9rpx;color:#4d7b54;font-size:15rpx}.section-row button i{width:8rpx;height:8rpx;transform:rotate(45deg);border-right:2rpx solid currentColor;border-bottom:2rpx solid currentColor}.section-row button i.expanded{transform:rotate(225deg)}.record-copy{display:-webkit-box;margin-top:11rpx;overflow:hidden;color:#424c45;font-size:16rpx;line-height:1.65;-webkit-box-orient:vertical;-webkit-line-clamp:2}.record-copy.expanded{display:block}.topic-list{display:flex;flex-wrap:wrap;gap:8rpx;margin-top:12rpx}.topic-list text{padding:6rpx 11rpx;border-radius:13rpx;color:#68736c;background:#f2f4f2;font-size:13rpx}
.information-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14rpx;margin-top:14rpx}.info-card{min-width:0;padding:16rpx}.section-row.compact>text{font-size:20rpx}.section-row.compact button{font-size:14rpx;white-space:nowrap}.section-row.compact button i{transform:rotate(-45deg)}.species-facts{height:139rpx;display:grid;grid-template-columns:43% 57%;align-items:center}.species-facts>image{width:100%;height:105rpx}.species-facts>view{min-width:0}.species-facts>view text{display:block;margin-top:8rpx;overflow:hidden;color:#667069;font-size:13rpx;text-overflow:ellipsis;white-space:nowrap}.species-facts b{color:#333e36;font-weight:700}.outline-button{width:100%;height:40rpx;display:flex!important;align-items:center;justify-content:center;gap:9rpx;border:1rpx solid #4d7d53!important;border-radius:9rpx!important;color:#46754c;font-size:14rpx}.book-icon{position:relative;width:18rpx;height:15rpx;border:1.5rpx solid currentColor;border-radius:2rpx}.book-icon:before{content:'';position:absolute;left:7rpx;top:-1rpx;bottom:-1rpx;border-left:1.5rpx solid currentColor}.ecosystem-body{display:grid;grid-template-columns:45% 55%;gap:10rpx;margin-top:13rpx}.ecosystem-body>image{width:100%;height:107rpx;border-radius:50%}.ecosystem-body>view{min-width:0}.ecosystem-body>view>text{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.ecosystem-body>view>text:first-child{font-size:16rpx;font-weight:700}.ecosystem-body>view>text:nth-child(2){margin-top:9rpx;color:#757d77;font-size:13rpx}.ecosystem-body>view>text:nth-child(3){margin-top:10rpx;color:#5a645d;font-size:13rpx}.progress-line{height:5rpx;margin-top:10rpx;border-radius:5rpx;background:#e5e8e5}.progress-line i{display:block;height:100%;border-radius:5rpx;background:#4a7c50}.observer-stack{height:39rpx;display:flex;align-items:center;justify-content:flex-end}.observer-stack image,.confirm-avatars image{width:27rpx;height:27rpx;margin-left:-6rpx;border:2rpx solid #fff;border-radius:50%}.observer-stack text{margin-left:6rpx;color:#747d76;font-size:13rpx}
.mini-map{position:relative;width:100%;height:112rpx;margin-top:13rpx!important;overflow:hidden;border-radius:10rpx!important;background:linear-gradient(128deg,#e9efdf,#dce9dc 53%,#b8dce2 54%,#a8d2dc)!important}.mini-map-canvas{position:absolute!important;inset:0}.road{position:absolute;width:220rpx;height:4rpx;border-radius:50%;background:rgba(255,255,255,.72)}.road-a{left:-25rpx;top:35rpx;transform:rotate(-12deg)}.road-b{left:8rpx;top:75rpx;transform:rotate(19deg)}.road-c{left:-30rpx;top:55rpx;transform:rotate(54deg)}.map-marker{position:absolute;left:50%;top:50%;width:30rpx;height:30rpx;transform:translate(-50%,-50%);display:flex;align-items:center;justify-content:center;border:5rpx solid rgba(255,255,255,.82);border-radius:50%;background:rgba(66,120,73,.2)}.map-marker i{width:12rpx;height:12rpx;border-radius:50%;background:#4d7e53}.map-caption{display:flex;align-items:flex-end;justify-content:space-between;margin-top:10rpx}.map-caption>view text{display:block;color:#747d76;font-size:12rpx}.map-caption>view text+text{margin-top:7rpx}.map-caption>button{width:32rpx;height:32rpx;display:flex!important;align-items:center;justify-content:center;border:1rpx solid #4e7c54!important;border-radius:9rpx!important}.map-caption>button i{width:10rpx;height:10rpx;border-top:2rpx solid #4e7c54;border-right:2rpx solid #4e7c54}.confirmation-vote{height:79rpx;margin-top:12rpx;padding:10rpx 13rpx;display:flex;align-items:center;border-radius:11rpx;background:#f3f5f2}.confirm-check{width:42rpx;height:42rpx;flex:none;display:flex;align-items:center;justify-content:center;border-radius:50%;color:#fff;background:#4d7c52;font-size:24rpx}.confirmation-vote>view:last-child{min-width:0;margin-left:12rpx}.confirmation-vote>view:last-child>text{font-size:14rpx;white-space:nowrap}.confirm-avatars{display:flex;align-items:center;margin:8rpx 0 0 7rpx}.confirm-avatars image{width:22rpx;height:22rpx}.confirm-avatars text{margin-left:5rpx;color:#7b837d;font-size:12rpx}.identification-flow{display:grid;grid-template-columns:1fr 20rpx 1fr;align-items:center;margin-top:10rpx}.identification-flow>view{height:72rpx;padding:12rpx;border-radius:10rpx;background:#f7f8f6}.identification-flow>view>text{display:block;color:#7a827c;font-size:12rpx}.identification-flow>view>text:last-child{margin-top:10rpx;color:#263129;font-size:15rpx}.identification-flow b{margin-left:8rpx;color:#3f7c4a;font-size:18rpx}.flow-arrow{text-align:center;font-size:22rpx}.tiny-verified{display:inline-flex;width:17rpx;height:17rpx;margin-left:4rpx;align-items:center;justify-content:center;border-radius:50%;color:#fff;background:#4c7a51;font-size:10rpx;font-style:normal}
.detail-actions{position:fixed;z-index:100;left:0;right:0;bottom:0;height:calc(88rpx + env(safe-area-inset-bottom));padding:0 22rpx env(safe-area-inset-bottom);display:grid;grid-template-columns:repeat(4,1fr);align-items:center;border-radius:29rpx 29rpx 0 0;background:rgba(255,255,255,.98);box-shadow:0 -8rpx 28rpx rgba(26,47,32,.08)}.detail-actions button{height:58rpx;display:flex!important;align-items:center;justify-content:center;gap:12rpx;border-right:1rpx solid #e3e7e3!important;color:#172119;font-size:18rpx}.detail-actions button:last-child{border-right:0!important}.detail-actions button.active{color:#3f7c4a}.heart-icon{position:relative;width:23rpx;height:21rpx;transform:rotate(-45deg);border:2rpx solid currentColor;border-top:0;border-right:0;border-radius:2rpx}.heart-icon:before,.heart-icon:after{content:'';position:absolute;border:2rpx solid currentColor;border-radius:50%;background:#fff}.heart-icon:before{width:13rpx;height:16rpx;left:-2rpx;top:-9rpx;border-right:0}.heart-icon:after{width:16rpx;height:13rpx;right:-9rpx;bottom:-2rpx;border-top:0}.active .heart-icon,.active .heart-icon:before,.active .heart-icon:after{background:#3f7c4a}.comment-icon{position:relative;width:25rpx;height:20rpx;border:2rpx solid currentColor;border-radius:5rpx}.comment-icon:after{content:'';position:absolute;left:4rpx;bottom:-6rpx;width:6rpx;height:6rpx;transform:skewY(-30deg);border-left:2rpx solid currentColor}.comment-icon b:before{content:'···';position:absolute;left:4rpx;top:-7rpx;font-size:16rpx}.star-icon{width:25rpx;height:25rpx;clip-path:polygon(50% 0,61% 35%,98% 35%,68% 56%,79% 94%,50% 72%,21% 94%,32% 56%,2% 35%,39% 35%);background:currentColor}.star-icon:after{content:'';display:block;width:15rpx;height:15rpx;margin:5rpx;clip-path:inherit;background:#fff}.active .star-icon:after{background:#3f7c4a}.share-icon{position:relative;width:23rpx;height:20rpx;border:2rpx solid currentColor;border-top:0;border-radius:3rpx}.share-icon:before{content:'';position:absolute;left:10rpx;top:-12rpx;width:10rpx;height:10rpx;transform:rotate(-45deg);border-top:2rpx solid currentColor;border-right:2rpx solid currentColor}.share-icon b{position:absolute;left:11rpx;top:-12rpx;width:2rpx;height:15rpx;background:currentColor}
.comments-overlay{position:fixed;z-index:160;inset:0;display:flex;align-items:flex-end;background:rgba(18,30,21,.32)}.comments-sheet{width:100%;height:61vh;padding:12rpx 24rpx calc(18rpx + env(safe-area-inset-bottom));display:flex;flex-direction:column;border-radius:28rpx 28rpx 0 0;background:#fff;box-shadow:0 -13rpx 42rpx rgba(21,39,26,.15)}.sheet-handle{width:45rpx;height:5rpx;margin:0 auto 20rpx;border-radius:5rpx;background:#d9ded9}.comments-title{position:relative;display:flex;align-items:center;justify-content:center;font-size:20rpx;font-weight:700}.comments-title button{position:absolute;right:0;font-size:30rpx}.comments-list{flex:1;height:0;margin-top:13rpx}.comment-row{display:flex;gap:12rpx;padding:15rpx 0;border-top:1rpx solid #edf0ed}.comment-row image{width:40rpx;height:40rpx;flex:none;border-radius:50%}.comment-row>view{flex:1}.comment-row text{display:block}.comment-row text:first-child{font-size:16rpx;font-weight:700}.comment-row text:nth-child(2){margin-top:6rpx;font-size:16rpx;line-height:1.5}.comment-row text:last-child{margin-top:5rpx;color:#929993;font-size:12rpx}.comment-empty{padding:70rpx 20rpx;text-align:center;color:#818a83;font-size:16rpx}.comment-composer{height:58rpx;display:flex;align-items:center;gap:9rpx}.comment-composer input{flex:1;height:48rpx;padding:0 16rpx;border-radius:18rpx;background:#f1f4f1;font-size:16rpx}.comment-composer button{width:65rpx;height:42rpx;border-radius:18rpx!important;color:#fff;background:#47784e!important;font-size:15rpx}
.detail-skeleton{min-height:100vh;background:#fff}.skeleton-hero{height:410rpx;background:linear-gradient(100deg,#e7ece8 25%,#f3f6f3 45%,#e7ece8 65%);background-size:220% 100%;animation:shimmer 1.5s infinite}.skeleton-sheet{padding:42rpx 32rpx}.skeleton-sheet i{display:block;height:80rpx;margin-bottom:16rpx;border-radius:18rpx;background:#edf1ed}.skeleton-sheet i:first-child{width:62%;height:43rpx}@keyframes shimmer{to{background-position:-220% 0}}
@media(prefers-reduced-motion:reduce){.skeleton-hero{animation:none}}
/* #ifdef H5 */
@media(min-width:700px){.detail-actions,.comments-overlay{left:50%;right:auto;width:440px;transform:translateX(-50%)}}
/* #endif */
</style>
