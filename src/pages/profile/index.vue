<template>
  <view class="profile-page">
    <view class="profile-header safe-top">
      <view><text class="page-title">我的</text><text class="page-subtitle">探索自然，记录生命之美</text></view>
      <view class="header-actions"><button class="plain-icon" aria-label="通知" @tap="showNotifications"><i class="bell-icon" /></button><button class="plain-icon" aria-label="设置" @tap="openSettings"><i class="gear-icon">⚙</i></button></view>
    </view>

    <view class="identity-card surface-card">
      <image class="identity-art" :src="deerIdentity" mode="aspectFit" />
      <view class="identity-main">
        <view class="avatar-wrap"><image :src="explorerAvatar" mode="aspectFill" /><button aria-label="更换头像" @tap="changeAvatar"><i class="mini-camera" /></button></view>
        <view class="identity-copy">
          <view class="name-line"><text>{{ displayName }}</text><button aria-label="编辑昵称" @tap="editProfile">⌁</button></view>
          <view class="role-line"><text>Lv.{{ profileData.user.level }}</text><span>{{ profileData.user.membership_title }}</span></view>
          <view class="meta-line"><i class="pin-mini" /><text>{{ profileData.user.location_name }}</text></view>
          <view class="meta-line"><i class="calendar-mini" /><text>加入 Earth Atlas&nbsp; {{ membershipDays }} 天</text></view>
        </view>
      </view>
      <view class="metric-strip">
        <button v-for="metric in metrics" :key="metric.label" class="metric-item" @tap="openMetric(metric)"><image :src="metric.icon" mode="aspectFit" /><b>{{ metric.value }}</b><text>{{ metric.label }}</text></button>
        <button class="honor-item" @tap="openHonors"><b>勋章荣誉</b><view><image v-for="badge in badges" :key="badge" :src="badge" mode="aspectFit" /></view><text>共 {{ profileData.stats.achievements }} 枚勋章 <i class="chevron" /></text></button>
      </view>
    </view>

    <view class="quick-card surface-card">
      <button v-for="action in quickActions" :key="action.key" class="quick-item" @tap="runAction(action)"><view :class="['line-icon', `icon-${action.icon}`]"><i /></view><text>{{ action.label }}</text></button>
    </view>

    <view class="content-card surface-card">
      <view class="section-head"><text>我的生态圈</text><button @tap="openAllEcosystems">查看全部 <i class="chevron" /></button></view>
      <scroll-view class="horizontal-scroll" scroll-x :show-scrollbar="false"><view class="ecosystem-track"><button v-for="item in ecosystems" :key="item.name" class="ecosystem-item" @tap="openEcosystem(item)"><view class="ecosystem-photo"><image :src="item.image" mode="aspectFill" /><span>{{ item.symbol }}</span></view><b>{{ item.name }}</b><text>{{ item.progress }}% 探索度</text></button><button class="ecosystem-item discover-more" @tap="openAllEcosystems"><view><i /><i /></view><b>发现更多生态圈</b></button></view></scroll-view>
    </view>

    <view id="recent-discoveries" class="content-card surface-card recent-card">
      <view class="section-head"><text>最近发现</text><button @tap="openAllRecords">全部记录 <i class="chevron" /></button></view>
      <view class="recent-grid"><button v-for="item in recentDiscoveries" :key="item.name" class="recent-item" @tap="openDiscovery(item)"><image :src="item.image" mode="aspectFill" /><view><b>{{ item.name }}</b><text>{{ item.place }}</text><small>{{ item.time }}</small></view></button><button class="record-more" @tap="startObservation"><i class="outline-camera" /><b>去记录</b><text>发现更多生命</text></button></view>
    </view>

    <view class="content-card surface-card tools-card">
      <view class="section-head"><text>探索工具</text></view>
      <view class="tool-grid"><button v-for="tool in tools" :key="tool.key" class="tool-item" @tap="runTool(tool)"><view :class="['tool-icon', `tool-${tool.icon}`]"><i /></view><b>{{ tool.label }}</b><text>{{ tool.hint }}</text></button></view>
    </view>

    <view class="content-card surface-card recommend-card">
      <view class="section-head"><text>为你推荐</text></view>
      <scroll-view class="horizontal-scroll" scroll-x :show-scrollbar="false"><view class="recommend-track"><button v-for="item in recommendations" :key="item.title" class="recommend-item" @tap="openRecommendation(item)"><view><image :src="item.image" mode="aspectFill" /><span>{{ item.tag }}</span></view><b>{{ item.title }}</b><text>{{ item.subtitle }}</text></button></view></scroll-view>
    </view>
    <BottomTabBar current="profile" />
  </view>
</template>

<script setup>
import { computed, onMounted, ref } from 'vue'
import BottomTabBar from '../../components/BottomTabBar.vue'
import { usersApi } from '../../api/users'
import { communityApi } from '../../api/community'
import explorerAvatar from '../../assets/profile/explorer-avatar.png'
import deerIdentity from '../../assets/profile/deer-identity.png'
import badgeSeedling from '../../assets/profile/badge-seedling.png'
import badgeCamera from '../../assets/profile/badge-camera.png'
import badgeMountain from '../../assets/profile/badge-mountain.png'
import observationsIcon from '../../assets/profile/metrics/observations.png'
import speciesIcon from '../../assets/profile/metrics/species.png'
import ecosystemsIcon from '../../assets/profile/metrics/ecosystems.png'
import pointsIcon from '../../assets/profile/metrics/points.png'
import wetlandImage from '../../assets/community/nearby/dalian-coast-map.webp'
import coastImage from '../../assets/community/missions/liaodong-event-hero.png'
import forestImage from '../../assets/community/deer-01.png'
import riverImage from '../../assets/community/wetland-birdwatching.png'
import spoonbillImage from '../../assets/community/nearby/black-faced-spoonbill.webp'
import sealImage from '../../assets/animals/phoca _largha.png'
import mushroomImage from '../../assets/community/nearby/termitomyces.webp'
import whaleImage from '../../assets/community/missions/spoonbill-mission-hero.png'
import birdEventImage from '../../assets/community/missions/liaodong-event-hero.png'
import fernImage from '../../assets/community/deer-02.png'

const fallbackProfile={user:{id:'',display_name:'自然探索者',level:12,membership_title:'资深观察家',location_name:'中国 · 杭州',created_at:'2025-09-21T00:00:00Z'},stats:{observations:268,species:128,ecosystems:5,xp:1200,achievements:18},observations:[]}
const profileData=ref(fallbackProfile)
const displayName=computed(()=>profileData.value.user.display_name||profileData.value.user.username||'自然探索者')
const membershipDays=computed(()=>Math.max(1,Math.round((Date.now()-new Date(profileData.value.user.created_at||'2025-09-21').getTime())/86400000)))
const badges=[badgeSeedling,badgeCamera,badgeMountain]
const compact=value=>Number(value||0)>=1000?`${(Number(value)/1000).toFixed(1)}k`:Number(value||0)
const metrics=computed(()=>[
  {key:'observations',label:'观察记录',value:profileData.value.stats.observations,icon:observationsIcon},
  {key:'species',label:'识别物种',value:profileData.value.stats.species,icon:speciesIcon},
  {key:'collections',label:'图鉴收藏',value:36,icon:speciesIcon},
  {key:'ecosystems',label:'生态圈',value:profileData.value.stats.ecosystems,icon:ecosystemsIcon},
  {key:'points',label:'获得积分',value:compact(profileData.value.stats.xp),icon:pointsIcon},
])
const quickActions=[{key:'recent',label:'最近记录',icon:'clock'},{key:'notes',label:'我的笔记',icon:'note'},{key:'favorites',label:'我的收藏',icon:'heart'},{key:'offline',label:'离线地图',icon:'map'},{key:'history',label:'识别历史',icon:'history'}]
const ecosystems=[{name:'西湖湿地',progress:66,image:wetlandImage,symbol:'❉'},{name:'千岛湖森林',progress:42,image:forestImage,symbol:'♜'},{name:'东海海洋',progress:37,image:coastImage,symbol:'◆'},{name:'钱塘江河口',progress:25,image:riverImage,symbol:'♞'}]
const fallbackDiscoveries=[{name:'黑脸琵鹭',place:'西湖湿地',time:'今天 08:32',image:spoonbillImage},{name:'斑海豹',place:'东海海洋',time:'昨天 14:18',image:sealImage},{name:'鸡枞菌',place:'千岛湖森林',time:'05.20 09:45',image:mushroomImage}]
const recentDiscoveries=computed(()=>profileData.value.observations?.length?profileData.value.observations.slice(0,3).map((item,index)=>({id:item.species_id,name:item.common_name||'待鉴定物种',place:item.address||'位置已模糊处理',time:formatObservationTime(item.observed_at),image:item.image_url||fallbackDiscoveries[index]?.image})):fallbackDiscoveries)
const tools=[{key:'species-list',label:'物种清单',hint:'我的观察清单',icon:'list'},{key:'calendar',label:'生命日历',hint:'物种观测日历',icon:'calendar'},{key:'eco-map',label:'生态地图',hint:'探索分布地图',icon:'location'},{key:'sync',label:'数据同步',hint:'云端备份',icon:'cloud'},{key:'statistics',label:'数据统计',hint:'探索数据报告',icon:'stats'},{key:'help',label:'帮助中心',hint:'使用帮助',icon:'help'}]
const recommendations=[{title:'小须鲸的迁徙之旅',subtitle:'了解它们的海洋生活',tag:'知识',image:whaleImage,route:'/pages/atlas/index'},{title:'5月观鸟活动招募',subtitle:'一起去发现自然之美',tag:'活动',image:birdEventImage,route:'/pages/community/missions'},{title:'春日植物识别挑战',subtitle:'识别植物赢取勋章',tag:'挑战',image:fernImage,route:'/pages/community/missions'},{title:'走进西湖湿地',subtitle:'生态之美，静待发现',tag:'故事',image:wetlandImage,route:'/pages/community/nearby'}]

onMounted(loadProfile)
async function loadProfile(){try{const me=await usersApi.me();if(me?.id)profileData.value=await usersApi.profile(me.id)}catch(_){try{const home=await communityApi.home();const userId=home?.feed?.items?.[0]?.user_id;if(userId)profileData.value=await usersApi.profile(userId)}catch(_){}}}
function formatObservationTime(value){if(!value)return'刚刚';const d=new Date(value);return`${String(d.getMonth()+1).padStart(2,'0')}.${String(d.getDate()).padStart(2,'0')} ${String(d.getHours()).padStart(2,'0')}:${String(d.getMinutes()).padStart(2,'0')}`}
function showNotifications(){uni.showToast({title:'暂无新通知',icon:'none'})} function openSettings(){uni.showToast({title:'设置中心即将开放',icon:'none'})} function editProfile(){uni.showToast({title:'编辑个人资料',icon:'none'})}
function changeAvatar(){uni.chooseImage({count:1,sizeType:['compressed'],success:()=>uni.showToast({title:'头像已选择，待上传',icon:'none'})})}
function openMetric(metric){if(metric.key==='ecosystems')return openAllEcosystems();if(metric.key==='observations')return openAllRecords();uni.showToast({title:metric.label,icon:'none'})}
function openHonors(){uni.showToast({title:`已获得 ${profileData.value.stats.achievements} 枚勋章`,icon:'none'})}
function runAction(action){if(action.key==='recent')return uni.pageScrollTo({selector:'#recent-discoveries',duration:260});if(action.key==='offline')return uni.navigateTo({url:'/pages/map/index'});uni.showToast({title:action.label,icon:'none'})}
function openAllEcosystems(){uni.navigateTo({url:'/pages/network/index'})} function openEcosystem(item){uni.showToast({title:`${item.name} · 探索度 ${item.progress}%`,icon:'none'})}
function openAllRecords(){profileData.value.user.id?uni.navigateTo({url:`/pages/community/profile?id=${profileData.value.user.id}`}):uni.showToast({title:'观察记录',icon:'none'})}
function openDiscovery(item){item.id?uni.navigateTo({url:`/pages/species/detail?id=${item.id}`}):uni.showToast({title:item.name,icon:'none'})} function startObservation(){uni.reLaunch({url:'/pages/observe/index'})}
function runTool(tool){if(tool.key==='eco-map')return uni.navigateTo({url:'/pages/map/index'});if(tool.key==='species-list')return uni.reLaunch({url:'/pages/atlas/index'});if(tool.key==='sync')return uni.showToast({title:'数据已同步',icon:'success'});uni.showToast({title:tool.label,icon:'none'})}
function openRecommendation(item){uni.navigateTo({url:item.route,fail:()=>uni.reLaunch({url:item.route})})}
</script>

<style lang="scss" scoped>
@import '../../styles/tokens.scss';
.profile-page{min-height:100vh;padding:0 28rpx calc(132rpx + env(safe-area-inset-bottom));overflow:hidden;background:#fff;color:#17231b}.profile-page button{margin:0;padding:0;border:0;background:transparent;line-height:1.2}.profile-page button:after{display:none}.surface-card{border:1rpx solid rgba(37,64,43,.075);border-radius:24rpx;background:#fff;box-shadow:0 8rpx 26rpx rgba(30,50,35,.06)}
.profile-header{height:176rpx;display:flex;align-items:flex-end;justify-content:space-between;padding-bottom:24rpx}.page-title{display:block;font-family:Georgia,'Songti SC','Noto Serif SC',serif;color:#174829;font-size:53rpx;font-weight:700;letter-spacing:2rpx;line-height:1}.page-subtitle{display:block;margin-top:14rpx;color:#333d36;font-size:20rpx;letter-spacing:.3rpx}.header-actions{display:flex;gap:27rpx;padding-bottom:27rpx}.plain-icon{width:35rpx;height:35rpx;display:flex;align-items:center;justify-content:center;color:#0d1710}.bell-icon{position:relative;width:22rpx;height:25rpx;border:2.5rpx solid currentColor;border-top-left-radius:13rpx;border-top-right-radius:13rpx;border-bottom:0}.bell-icon:before{content:'';position:absolute;left:-5rpx;right:-5rpx;bottom:-4rpx;border-top:2.5rpx solid currentColor}.bell-icon:after{content:'';position:absolute;left:8rpx;bottom:-9rpx;width:6rpx;height:4rpx;border-radius:0 0 5rpx 5rpx;background:currentColor}.gear-icon{font-size:30rpx;font-style:normal;font-weight:400;line-height:1}
.identity-card{position:relative;min-height:372rpx;overflow:hidden}.identity-art{position:absolute;z-index:0;right:-8rpx;top:-27rpx;width:410rpx;height:246rpx;opacity:.96}.identity-main{position:relative;z-index:2;height:209rpx;display:flex;align-items:center;padding:10rpx 18rpx 0}.avatar-wrap{position:relative;width:139rpx;height:139rpx;flex:none;border-radius:50%;background:#f2f4ed}.avatar-wrap>image{width:100%;height:100%;border:3rpx solid #fff;border-radius:50%;box-shadow:0 6rpx 18rpx rgba(24,52,30,.08)}.avatar-wrap button{position:absolute;right:-2rpx;bottom:3rpx;width:39rpx;height:39rpx;display:flex;align-items:center;justify-content:center;border:3rpx solid #fff!important;border-radius:50%;background:#386f3e}.mini-camera{position:relative;width:19rpx;height:14rpx;border:2rpx solid #fff;border-radius:3rpx}.mini-camera:before{content:'';position:absolute;left:4rpx;top:-5rpx;width:9rpx;height:5rpx;border-radius:2rpx;background:#fff}.mini-camera:after{content:'';position:absolute;left:6rpx;top:3rpx;width:5rpx;height:5rpx;border:2rpx solid #fff;border-radius:50%}.identity-copy{min-width:0;margin-left:32rpx;padding-bottom:3rpx}.name-line{display:flex;align-items:center;gap:17rpx}.name-line>text{font-family:Georgia,'Songti SC','Noto Serif SC',serif;font-size:32rpx;font-weight:700}.name-line button{color:#315e3a;font-size:25rpx}.role-line{height:41rpx;margin-top:8rpx;display:flex;align-items:center;gap:14rpx}.role-line text{padding:5rpx 12rpx;border-radius:7rpx;background:#dce8d7;color:#314336;font-size:16rpx}.role-line span{color:#39443d;font-size:17rpx}.meta-line{display:flex;align-items:center;gap:10rpx;height:31rpx;color:#48524b;font-size:16rpx}.pin-mini{width:12rpx;height:12rpx;border:2rpx solid currentColor;border-radius:50% 50% 50% 0;transform:rotate(-45deg)}.calendar-mini{position:relative;width:15rpx;height:14rpx;border:2rpx solid currentColor;border-radius:2rpx}.calendar-mini:after{content:'';position:absolute;left:-2rpx;right:-2rpx;top:3rpx;border-top:2rpx solid currentColor}
.metric-strip{position:relative;z-index:2;min-height:158rpx;display:grid;grid-template-columns:repeat(5,1fr) 1.48fr;align-items:center;padding:10rpx 15rpx 15rpx;border-top:1rpx solid #eef1ed;background:rgba(255,255,255,.96)}.metric-item{height:109rpx;display:flex;flex-direction:column;align-items:center;justify-content:center;border-right:1rpx solid #e5eae5!important}.metric-item image{width:36rpx;height:36rpx;margin-bottom:2rpx}.metric-item b{font-size:24rpx;font-weight:500}.metric-item text{margin-top:6rpx;color:#404a43;font-size:14rpx;white-space:nowrap}.honor-item{height:112rpx;padding-left:18rpx;text-align:left}.honor-item>b,.honor-item>text{display:block}.honor-item>b{font-size:16rpx}.honor-item>view{height:49rpx;display:flex;align-items:center;gap:3rpx}.honor-item image{width:42rpx;height:42rpx}.honor-item>text{display:flex;align-items:center;justify-content:space-between;color:#4c554f;font-size:14rpx}.chevron{display:inline-block;width:8rpx;height:8rpx;transform:rotate(-45deg);border-right:2rpx solid currentColor;border-bottom:2rpx solid currentColor}
.quick-card{height:114rpx;margin-top:18rpx;display:grid;grid-template-columns:repeat(5,1fr);padding:8rpx 10rpx}.quick-item{position:relative;display:flex;flex-direction:column;align-items:center;justify-content:center}.quick-item+.quick-item:before{content:'';position:absolute;left:0;top:22rpx;height:66rpx;border-left:1rpx solid #e5e9e5}.quick-item>text{margin-top:10rpx;font-size:16rpx;font-weight:600}.line-icon,.tool-icon{position:relative;width:34rpx;height:34rpx;color:#255c31}.line-icon:before,.line-icon:after,.line-icon i,.tool-icon:before,.tool-icon:after,.tool-icon i{box-sizing:border-box}.icon-clock{border:2rpx solid currentColor;border-radius:50%}.icon-clock:before{content:'';position:absolute;left:16rpx;top:7rpx;width:2rpx;height:11rpx;background:currentColor}.icon-clock:after{content:'';position:absolute;left:16rpx;top:17rpx;width:8rpx;height:2rpx;transform:rotate(15deg);transform-origin:left;background:currentColor}.icon-note{border:2rpx solid currentColor;border-radius:3rpx}.icon-note:before{content:'≡';position:absolute;left:7rpx;top:2rpx;font-size:24rpx}.icon-heart:before{content:'♡';position:absolute;left:-1rpx;top:-8rpx;font-family:Georgia,serif;font-size:47rpx}.icon-map:before{content:'';position:absolute;inset:2rpx;border:2rpx solid currentColor;clip-path:polygon(0 15%,32% 0,67% 15%,100% 0,100% 85%,67% 100%,32% 85%,0 100%)}.icon-map:after{content:'';position:absolute;left:13rpx;top:5rpx;width:8rpx;height:8rpx;border:2rpx solid currentColor;border-radius:50% 50% 50% 0;transform:rotate(-45deg)}.icon-history{border:2rpx dashed currentColor;border-radius:50%}.icon-history:before{content:'';position:absolute;left:15rpx;top:7rpx;width:2rpx;height:10rpx;background:currentColor}.icon-history:after{content:'';position:absolute;left:15rpx;top:16rpx;width:7rpx;height:2rpx;background:currentColor}
.content-card{margin-top:18rpx;padding:20rpx 22rpx}.section-head{height:34rpx;display:flex;align-items:center;justify-content:space-between}.section-head>text{font-size:21rpx;font-weight:700}.section-head button{display:flex;align-items:center;gap:9rpx;color:#3d7147;font-size:15rpx}.horizontal-scroll{width:calc(100% + 22rpx)}.ecosystem-track{display:flex;gap:20rpx;width:max-content;padding:17rpx 22rpx 0 1rpx}.ecosystem-item{width:112rpx;flex:none;text-align:center}.ecosystem-photo{position:relative;width:94rpx;height:94rpx;margin:auto;overflow:hidden;border-radius:50%;background:#eef3eb}.ecosystem-photo image{width:100%;height:100%}.ecosystem-photo span{position:absolute;left:0;top:0;width:32rpx;height:32rpx;display:flex;align-items:center;justify-content:center;border:2rpx solid #fff;border-radius:50%;color:#fff;background:#386f3e;font-size:15rpx}.ecosystem-item>b,.ecosystem-item>text{display:block;white-space:nowrap}.ecosystem-item>b{margin-top:8rpx;font-size:16rpx}.ecosystem-item>text{margin-top:4rpx;color:#69736c;font-size:13rpx}.discover-more>view{position:relative;width:94rpx;height:94rpx;margin:auto;border:2rpx dashed #b8c7b9;border-radius:50%}.discover-more>view i{position:absolute;left:35rpx;top:45rpx;width:24rpx;height:2rpx;background:#3c7445}.discover-more>view i:last-child{transform:rotate(90deg)}.discover-more>b{font-size:14rpx}
.recent-card{padding-bottom:18rpx}.recent-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:14rpx;margin-top:15rpx}.recent-item{min-width:0;display:grid;grid-template-columns:72rpx 1fr;gap:9rpx;text-align:left}.recent-item image{width:72rpx;height:92rpx;border-radius:10rpx;background:#edf1eb}.recent-item view{min-width:0;padding-top:2rpx}.recent-item b,.recent-item text,.recent-item small{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.recent-item b{font-size:16rpx}.recent-item text,.recent-item small{margin-top:8rpx;color:#6f7872;font-size:12rpx}.record-more{min-height:92rpx;display:flex;flex-direction:column;align-items:center;justify-content:center;border-radius:11rpx!important;background:#f1f5ef!important}.record-more b{margin-top:5rpx;color:#31683b;font-size:15rpx}.record-more text{margin-top:5rpx;color:#79817c;font-size:11rpx}.outline-camera{position:relative;width:27rpx;height:20rpx;border:2rpx solid #2d6537;border-radius:4rpx}.outline-camera:before{content:'';position:absolute;left:7rpx;top:-6rpx;width:11rpx;height:6rpx;border-radius:3rpx;background:#2d6537}.outline-camera:after{content:'';position:absolute;left:8rpx;top:5rpx;width:7rpx;height:7rpx;border:2rpx solid #2d6537;border-radius:50%}
.tools-card{padding-bottom:19rpx}.tool-grid{display:grid;grid-template-columns:repeat(6,1fr);margin-top:15rpx}.tool-item{position:relative;min-width:0;text-align:center}.tool-item+.tool-item:before{content:'';position:absolute;left:0;top:10rpx;height:73rpx;border-left:1rpx solid #e8ebe7}.tool-item b,.tool-item text{display:block;white-space:nowrap}.tool-item b{margin-top:7rpx;color:#3e4941;font-size:14rpx}.tool-item text{margin-top:5rpx;color:#8a918c;font-size:11rpx}.tool-icon{width:31rpx;height:31rpx;margin:auto;border:2rpx solid #2e6538;border-radius:5rpx;color:#2e6538}.tool-list:before{content:'≡';font-size:22rpx}.tool-calendar:before{content:'⌗';font-size:22rpx}.tool-location{border-radius:50% 50% 50% 0;transform:rotate(-45deg)}.tool-location:before{content:'';position:absolute;left:8rpx;top:8rpx;width:8rpx;height:8rpx;border:2rpx solid currentColor;border-radius:50%}.tool-cloud{border:0}.tool-cloud:before{content:'☁';position:absolute;left:-1rpx;top:-8rpx;font-size:38rpx}.tool-cloud:after{content:'↑';position:absolute;left:10rpx;top:8rpx;font-size:16rpx}.tool-stats{border-radius:50%}.tool-stats:before{content:'↗';font-size:22rpx}.tool-help{border-radius:50%}.tool-help:before{content:'?';font-size:21rpx}
.recommend-card{padding-bottom:17rpx}.recommend-track{display:flex;gap:10rpx;width:max-content;padding:15rpx 22rpx 0 0}.recommend-item{width:175rpx;flex:none;text-align:left}.recommend-item>view{position:relative;width:100%;height:86rpx;overflow:hidden;border-radius:10rpx}.recommend-item image{width:100%;height:100%}.recommend-item span{position:absolute;left:5rpx;bottom:5rpx;padding:3rpx 7rpx;border-radius:7rpx;color:#fff;background:rgba(48,112,56,.88);font-size:11rpx}.recommend-item>b,.recommend-item>text{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}.recommend-item>b{margin-top:7rpx;font-size:15rpx}.recommend-item>text{margin-top:4rpx;color:#7a827d;font-size:12rpx}
/* #ifdef H5 */
@media(min-width:700px){.profile-page{width:440px;margin:0 auto}.recent-item{grid-template-columns:55px 1fr}.recent-item image{width:55px}}
/* #endif */
</style>
