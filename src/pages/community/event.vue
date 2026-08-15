<template>
  <view class="event-page">
    <view class="top-safe" />
    <view class="page-head">
      <button class="circle-btn back" aria-label="返回" @tap="goBack">‹</button>
      <text>{{ isMission ? '任务详情' : '活动详情' }}</text>
      <view class="head-actions"><button aria-label="分享" @tap="shareEvent">⇧</button><button aria-label="更多" @tap="moreEvent">•••</button></view>
    </view>

    <view class="event-hero">
      <image :src="detail?.cover_url || detail?.image_url" mode="aspectFill" />
      <view class="hero-shade" />
      <view class="hero-tags"><text>{{ isMission ? '自然任务' : '线下活动' }}</text><text>报名中</text></view>
      <button :class="['favorite', { active: favorited }]" @tap="toggleFavorite">♡ <text>{{ favorited ? '已收藏' : '收藏' }}</text></button>
      <view class="hero-title"><text>{{ title }}</text><small>{{ subtitle }}</small></view>
      <view class="hero-meta">
        <view><i>□</i><text><strong>{{ dateLabel }}</strong><small>{{ timeLabel }}</small></text></view>
        <view><i>⌖</i><text><strong>{{ locationTitle }}</strong><small>{{ locationDetail }}</small></text></view>
        <view><i>♧</i><text><strong>{{ registeredCount }} / {{ capacity }} 人</strong><small>已报名人数</small></text></view>
      </view>
    </view>

    <view class="content-card intro-card">
      <text class="card-title">{{ isMission ? '任务简介' : '活动简介' }}</text>
      <text class="intro-copy">{{ description }}</text>
      <view class="tag-row"><text v-for="tag in tags" :key="tag">{{ tag }}</text></view>
    </view>

    <view class="content-card">
      <text class="card-title">{{ isMission ? '参与信息' : '活动信息' }}</text>
      <view class="info-grid">
        <view v-for="item in infoItems" :key="item.title"><text class="info-icon">{{ item.icon }}</text><view><strong>{{ item.title }}</strong><text>{{ item.value }}</text><small>{{ item.note }}</small></view></view>
      </view>
    </view>

    <view class="content-card">
      <text class="card-title">{{ isMission ? '任务收获' : '活动亮点' }}</text>
      <view class="highlights">
        <view v-for="item in highlights" :key="item.title"><text>{{ item.icon }}</text><strong>{{ item.title }}</strong><small>{{ item.desc }}</small></view>
      </view>
    </view>

    <view class="content-card schedule-card">
      <text class="card-title">{{ isMission ? '参与步骤' : '活动流程' }}</text>
      <scroll-view scroll-x :show-scrollbar="false"><view class="timeline">
        <view v-for="(item,index) in schedule" :key="item.time" class="timeline-item">
          <text class="time">{{ item.time }}</text><i /><text class="timeline-icon">{{ item.icon }}</text><strong>{{ item.title }}</strong><small>{{ item.note }}</small>
          <span v-if="index < schedule.length - 1" />
        </view>
      </view></scroll-view>
    </view>

    <view class="content-card organizer-card">
      <text class="card-title">组织方</text>
      <view class="organizer-row"><view class="org-logo">♧</view><view class="org-copy"><strong>{{ organizer.name }} <text v-if="organizer.is_verified">●</text></strong><text>{{ organizer.summary }}</text><small>已组织 {{ organizer.events_count || 0 }} 场活动　|　{{ organizer.participants_count || 0 }} 人参与</small></view><button :class="{ active: followed }" @tap="followed = !followed">{{ followed ? '已关注' : '关注' }}</button></view>
    </view>

    <view class="bottom-action safe-bottom">
      <button class="consult" @tap="consult">{{ isMission ? '任务咨询' : '活动咨询' }} <text>▢</text></button>
      <button :class="['register', { registered }]" @tap="toggleRegister">{{ registered ? '已报名 · 取消报名' : (isMission ? '立即参与' : '立即报名') }}</button>
    </view>

    <view v-if="consultOpen" class="overlay" @tap="consultOpen=false"><view class="consult-sheet" @tap.stop><i/><strong>{{ isMission ? '任务咨询' : '活动咨询' }}</strong><textarea v-model="inquiry" placeholder="请输入想咨询的问题" maxlength="300"/><button @tap="submitInquiry">提交咨询</button></view></view>
  </view>
</template>

<script setup>
import { computed, ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import { communityApi } from '../../api/community'
import { missionApi } from '../../api/missions'

const eventId=ref(''),isMission=ref(false),detail=ref(null)
const favorited=ref(false),followed=ref(false),registered=ref(false),consultOpen=ref(false),inquiry=ref('')
const title=computed(()=>detail.value?.title||''),subtitle=computed(()=>detail.value?.subtitle||detail.value?.summary||''),description=computed(()=>detail.value?.description||detail.value?.summary||'')
const registeredCount=computed(()=>detail.value?.registrations_count??detail.value?.participants_count??0),capacity=computed(()=>detail.value?.capacity??detail.value?.target_count??0)
const dateLabel=computed(()=>isMission.value?dateRange(detail.value?.start_date,detail.value?.end_date):formatDate(detail.value?.starts_at))
const timeLabel=computed(()=>isMission.value?(detail.value?.is_long_term?'长期开放记录':'按任务周期提交'):timeRange(detail.value?.starts_at,detail.value?.ends_at))
const locationTitle=computed(()=>isMission.value?(detail.value?.region_label||'全国范围'):(detail.value?.city||'')),locationDetail=computed(()=>isMission.value?(detail.value?.scope_type||'GPS 自动匹配'):(detail.value?.venue||''))
const tags=computed(()=>isMission.value?[detail.value?.category,detail.value?.mission_type,detail.value?.status_text].filter(Boolean):(detail.value?.tags||[]))
const organizer=computed(()=>detail.value?.organization||{name:detail.value?.organizer_name||'Earth Atlas 公民科学项目',summary:'连接公众观察与自然保护行动',is_verified:true,events_count:0,participants_count:detail.value?.participants_count||0})
const infoItems=computed(()=>isMission.value?[
  {icon:'◷',title:'任务周期',value:dateLabel.value,note:detail.value?.is_long_term?'长期开放':'按周期开展'},{icon:'⌖',title:'覆盖范围',value:detail.value?.region_label,note:'GPS 自动匹配'},{icon:'⚑',title:'记录目标',value:`${detail.value?.target_count||0} 条`,note:detail.value?.category},
  {icon:'♧',title:'已参与',value:`${detail.value?.participants_count||0} 人`,note:`累计 ${detail.value?.records_count||0} 条`},{icon:'◎',title:'任务进度',value:`${detail.value?.progress_percent||0}%`,note:'有效记录计入进度'},{icon:'✓',title:'贡献奖励',value:`${detail.value?.xp_reward||0} 积分`,note:'完成后发放'},
]:[
  {icon:'◷',title:'活动时间',value:dateLabel.value,note:timeLabel.value},{icon:'⌖',title:'集合地点',value:detail.value?.venue,note:detail.value?.city},{icon:'⚑',title:'活动类型',value:detail.value?.event_type,note:detail.value?.participation_mode},
  {icon:'♧',title:'活动人数',value:`${registeredCount.value} / ${capacity.value} 人`,note:'报满即止'},{icon:'¥',title:'活动费用',value:Number(detail.value?.fee_amount||0)===0?'免费':`${detail.value.fee_amount} ${detail.value.fee_currency}`,note:detail.value?.fee_note},{icon:'✓',title:'适合人群',value:detail.value?.audience,note:''},
])
const highlights=computed(()=>(detail.value?.highlights||[]).map(item=>({icon:iconFor(item.icon_key),title:item.title,desc:item.description})))
const schedule=computed(()=>(detail.value?.schedule||[]).map(item=>({time:item.time_label,icon:iconFor(item.icon_key),title:item.title,note:item.description})))

onLoad(async options=>{eventId.value=options?.id||options?.missionId||'';isMission.value=options?.mode==='mission';try{detail.value=isMission.value?await missionApi.detail(eventId.value):await communityApi.event(eventId.value);favorited.value=!!detail.value.is_favorited;registered.value=isMission.value?!!detail.value.user_status:['registered','checked_in'].includes(detail.value.registration_status)}catch(e){uni.showToast({title:e.message||'详情加载失败',icon:'none'})}})
function iconFor(key){return({guide:'◉',record:'▤',science:'♢',award:'♧',checkin:'✓',survey:'♧',finish:'⚑'})[key]||'♧'}
function formatDate(value){if(!value)return'';const d=new Date(value);return`${d.getFullYear()}.${String(d.getMonth()+1).padStart(2,'0')}.${String(d.getDate()).padStart(2,'0')}`}
function timeRange(start,end){if(!start||!end)return'';const a=new Date(start),b=new Date(end);return`${String(a.getHours()).padStart(2,'0')}:${String(a.getMinutes()).padStart(2,'0')} – ${String(b.getHours()).padStart(2,'0')}:${String(b.getMinutes()).padStart(2,'0')}`}
function dateRange(start,end){return[formatDate(start),formatDate(end)].filter(Boolean).join(' — ')}
function goBack(){uni.navigateBack({fail:()=>uni.reLaunch({url:'/pages/community/index'})})}
function shareEvent(){uni.setClipboardData({data:title.value,success:()=>uni.showToast({title:'活动信息已复制',icon:'none'})})}
function moreEvent(){uni.showActionSheet({itemList:['举报活动','复制活动标题']})}
async function toggleFavorite(){if(isMission.value)return;const next=!favorited.value;try{await communityApi.favoriteEvent(eventId.value,next);favorited.value=next}catch(e){uni.showToast({title:e.message||'请先登录',icon:'none'})}}
async function toggleRegister(){try{if(isMission.value){await missionApi.join(eventId.value);registered.value=true;detail.value.participants_count++}else if(registered.value){await communityApi.cancelRegistration(eventId.value);registered.value=false;detail.value.registrations_count=Math.max(0,detail.value.registrations_count-1)}else{await communityApi.register(eventId.value);registered.value=true;detail.value.registrations_count++}}catch(e){uni.showToast({title:e.message||'请先登录',icon:'none'})}}
function consult(){consultOpen.value=true}
async function submitInquiry(){if(!inquiry.value.trim())return uni.showToast({title:'请输入咨询内容',icon:'none'});try{if(!isMission.value)await communityApi.inquireEvent(eventId.value,inquiry.value.trim());consultOpen.value=false;inquiry.value='';uni.showToast({title:'已提交',icon:'success'})}catch(e){uni.showToast({title:e.message||'请先登录',icon:'none'})}}
</script>

<style lang="scss" scoped>
.event-page{--green:#346f3a;min-height:100vh;max-width:880rpx;margin:0 auto;padding:0 24rpx 170rpx;background:#fff;color:#181b18;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif}.top-safe{height:calc(env(safe-area-inset-top) + 22rpx)}button{border:0;background:none;margin:0;padding:0;line-height:inherit}.page-head{height:92rpx;display:grid;grid-template-columns:74rpx 1fr 140rpx;align-items:center}.page-head>text{font:700 33rpx/1 Georgia,"Songti SC",serif}.circle-btn,.head-actions button{width:62rpx;height:62rpx;border-radius:50%;border:1rpx solid #edf0ed;background:#fff;box-shadow:0 4rpx 16rpx rgba(30,45,32,.05)}.back{font-size:51rpx}.head-actions{display:flex;gap:8rpx;justify-content:flex-end}.head-actions button{font-size:25rpx}.event-hero{position:relative;height:442rpx;overflow:hidden;border-radius:23rpx}.event-hero>image,.hero-shade{position:absolute;width:100%;height:100%}.hero-shade{background:linear-gradient(180deg,rgba(10,20,12,.02) 27%,rgba(8,15,9,.72) 100%)}.hero-tags{position:absolute;top:24rpx;left:24rpx;display:flex;gap:12rpx}.hero-tags text,.favorite{padding:8rpx 15rpx;border-radius:13rpx;background:rgba(255,255,255,.9);font-size:17rpx}.hero-tags text:first-child{color:#fff;background:rgba(52,111,58,.88)}.favorite{position:absolute;right:22rpx;top:22rpx;font-size:26rpx}.favorite text{font-size:17rpx;font-weight:600}.favorite.active{color:var(--green)}.hero-title{position:absolute;left:26rpx;bottom:128rpx;display:flex;flex-direction:column;color:#fff}.hero-title>text{font:700 34rpx/1.2 Georgia,"Songti SC",serif}.hero-title small{margin-top:12rpx;font-size:20rpx}.hero-meta{position:absolute;left:22rpx;right:22rpx;bottom:20rpx;min-height:88rpx;display:grid;grid-template-columns:1.05fr 1.25fr .9fr;align-items:center;border-radius:17rpx;background:rgba(12,23,13,.7);backdrop-filter:blur(10rpx);color:#fff}.hero-meta>view{height:58rpx;padding:0 16rpx;display:flex;align-items:center;gap:12rpx;border-right:1rpx solid rgba(255,255,255,.28)}.hero-meta>view:last-child{border:0}.hero-meta i{font-size:26rpx;font-style:normal}.hero-meta view text{display:flex;flex-direction:column}.hero-meta strong{font-size:18rpx}.hero-meta small{font-size:14rpx;margin-top:5rpx;color:rgba(255,255,255,.8)}.content-card{margin-top:14rpx;padding:22rpx 24rpx;border:1rpx solid #e9ece8;border-radius:21rpx;background:#fff;box-shadow:0 6rpx 20rpx rgba(27,49,31,.045)}.card-title{display:block;font:700 24rpx/1 Georgia,"Songti SC",serif}.intro-copy{display:block;margin-top:15rpx;font-size:18rpx;line-height:1.65;color:#4d534d}.tag-row{display:flex;gap:11rpx;flex-wrap:wrap;margin-top:13rpx}.tag-row text{padding:6rpx 15rpx;border-radius:15rpx;background:#f3f5f2;color:#60655f;font-size:15rpx}.info-grid{display:grid;grid-template-columns:repeat(3,1fr);margin-top:20rpx}.info-grid>view{min-height:90rpx;padding:0 16rpx;display:flex;gap:10rpx;border-right:1rpx solid #edf0ec}.info-grid>view:nth-child(3n){border-right:0}.info-grid>view:nth-child(n+4){padding-top:20rpx}.info-icon{color:var(--green);font-size:28rpx}.info-grid view view{display:flex;flex-direction:column;gap:4rpx}.info-grid strong{font-size:16rpx}.info-grid view text{font-size:15rpx}.info-grid small{font-size:14rpx;color:#747a73}.highlights{display:grid;grid-template-columns:repeat(5,1fr);gap:8rpx;margin-top:19rpx}.highlights>view{min-height:113rpx;padding:13rpx 6rpx;display:flex;align-items:center;flex-direction:column;border-radius:14rpx;background:linear-gradient(180deg,#f8faf7,#fbfbfa);text-align:center}.highlights>view>text{font-size:29rpx;color:var(--green)}.highlights strong{margin:8rpx 0 5rpx;font-size:14rpx;color:#315d35}.highlights small{white-space:pre-line;font-size:12rpx;line-height:1.35;color:#757a74}.schedule-card scroll-view{width:100%;margin-top:20rpx}.timeline{display:flex;min-width:700rpx}.timeline-item{position:relative;flex:0 0 116rpx;display:flex;flex-direction:column;align-items:center;text-align:center}.timeline-item .time{font-size:14rpx;color:#555b54}.timeline-item i{z-index:2;width:10rpx;height:10rpx;margin:12rpx 0;border-radius:50%;background:var(--green)}.timeline-item span{position:absolute;top:43rpx;left:58rpx;width:116rpx;height:2rpx;background:#cad9ca}.timeline-icon{font-size:26rpx;color:var(--green)}.timeline-item strong{font-size:14rpx;margin-top:6rpx}.timeline-item small{font-size:12rpx;color:#727771;margin-top:4rpx}.organizer-row{display:grid;grid-template-columns:66rpx 1fr 104rpx;gap:14rpx;align-items:center;margin-top:18rpx}.org-logo{width:66rpx;height:66rpx;border-radius:50%;display:flex;align-items:center;justify-content:center;background:linear-gradient(145deg,#467c45,#234c2d);color:#fff;font-size:32rpx}.org-copy{display:flex;flex-direction:column;gap:5rpx}.org-copy strong{font-size:17rpx}.org-copy strong text{color:var(--green);font-size:12rpx}.org-copy>text,.org-copy small{font-size:14rpx;color:#737872}.organizer-row button{height:39rpx;border:1rpx solid var(--green);border-radius:9rpx;color:var(--green);font-size:16rpx}.organizer-row button.active{background:var(--green);color:#fff}.bottom-action{position:fixed;z-index:50;left:50%;bottom:0;width:min(100%,440px);min-height:90rpx;padding:12rpx 24rpx calc(12rpx + env(safe-area-inset-bottom));transform:translateX(-50%);display:grid;grid-template-columns:200rpx 1fr;gap:18rpx;background:rgba(255,255,255,.96);box-shadow:0 -9rpx 28rpx rgba(28,46,31,.08)}.bottom-action button{height:64rpx;border-radius:30rpx;font-size:20rpx}.consult{text-align:left}.consult text{margin-left:20rpx;font-size:28rpx}.register{background:linear-gradient(90deg,#397a3f,#2d6734);color:#fff}.register.registered{background:#edf3eb;color:#356f39;border:1rpx solid #356f39}.overlay{position:fixed;z-index:100;inset:0;background:rgba(13,22,15,.38);display:flex;align-items:flex-end;justify-content:center}.consult-sheet{width:min(100%,440px);padding:18rpx 28rpx calc(30rpx + env(safe-area-inset-bottom));border-radius:28rpx 28rpx 0 0;background:#fff;display:flex;flex-direction:column;gap:18rpx}.consult-sheet>i{align-self:center;width:64rpx;height:7rpx;border-radius:5rpx;background:#daddd9}.consult-sheet strong{font-size:24rpx}.consult-sheet textarea{width:100%;height:150rpx;padding:18rpx;border-radius:16rpx;background:#f5f6f4;font-size:18rpx}.consult-sheet button{height:62rpx;border-radius:31rpx;background:var(--green);color:#fff}@media(min-width:700px){.event-page{max-width:440px;padding-left:12px;padding-right:12px}.top-safe{height:22px}}
.event-hero{height:500rpx}.hero-title{bottom:154rpx}.hero-meta{min-height:112rpx}.hero-meta>view{height:78rpx;padding:0 8rpx;display:grid;grid-template-columns:22rpx minmax(0,1fr);gap:5rpx}.hero-meta strong{font-size:15rpx;line-height:1.25}.hero-meta small{font-size:12rpx;line-height:1.25;margin-top:4rpx}
</style>
