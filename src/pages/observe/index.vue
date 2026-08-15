<template>
  <view class="camera-page">
    <template v-if="!photo">
      <view class="camera-header safe-top">
        <view class="header-row"><button class="close" @tap="goHome">⌄</button><text>拍照识别</text><view><button class="gallery-icon" @tap="choose('album')"><i/><i/></button><button class="help">?</button></view></view>
        <scroll-view scroll-x :show-scrollbar="false"><view class="mode-tabs"><view v-for="item in modes" :key="item.name" :class="{active:mode===item.name}" @tap="mode=item.name"><text>{{item.icon}}</text><text>{{item.name}}</text></view></view></scroll-view>
      </view>

      <view class="viewfinder">
        <image class="live-image" :src="cameraSample" mode="aspectFill"/>
        <view class="capture-note">请将拍摄主体置于框内，保持清晰</view>
        <view class="focus-frame"><i class="tl"/><i class="tr"/><i class="bl"/><i class="br"/><view class="grid-line v1"/><view class="grid-line v2"/><view class="grid-line h1"/><view class="grid-line h2"/></view>
        <view class="zoom"><text>0.5</text><text class="active">1x</text><text>2</text></view>
        <view :class="['torch',{active:torch}]" @tap="torch=!torch"><view>♧</view><text>手电筒</text></view>
      </view>

      <view class="controls-sheet">
        <view class="grabber"/>
        <view class="tips-card">
          <view class="atlas-promo"><view class="mini-cards"><image :src="parrot" mode="aspectFit"/><i/><i/></view><view><text>探索更多</text><text>生物图鉴</text></view><button @tap="openAtlas">›</button></view>
          <view class="tips"><text>♧　识别小贴士</text><text>✓　光线充足，避免逆光</text><text>✓　主体清晰，尽量对焦</text><text>✓　拍摄完整，不要遮挡</text></view>
        </view>
        <view class="capture-controls">
          <view @tap="choose('album')"><button class="round gallery-icon"><i/><i/></button><text>相册</text></view>
          <button class="shutter" @tap="choose('camera')"><i/></button>
          <view @tap="switchCamera"><button class="round switch">↻</button><text>切换镜头</text></view>
        </view>
      </view>
    </template>

    <template v-else>
      <view class="preview-header safe-top"><button @tap="reset">‹</button><text>确认照片</text><button @tap="reset">重拍</button></view>
      <image class="preview-image" :src="photo" mode="aspectFill"/>
      <view class="result-sheet">
        <view v-if="stage==='preview'" class="quality"><view><i/>照片质量良好</view><text>主体清晰，可开始 AI 识别</text></view>
        <view v-if="stage==='analysing'" class="analysing"><i/><text>正在分析物种特征</text><text>结合图像、位置和分类信息进行判断</text></view>
        <view v-if="stage==='results'" class="results"><text>识别结果</text><view v-for="(item,index) in results" :key="item.latin" :class="{active:selected===index}" @tap="selected=index"><b>{{index+1}}</b><view><text>{{item.name}}</text><text>{{item.latin}}</text></view><strong>{{item.score}}%</strong></view></view>
        <button v-if="stage==='preview'" class="identify" @tap="identify">开始识别</button>
        <button v-if="stage==='results'" class="identify" @tap="submit">确认并保存观察</button>
      </view>
    </template>
    <BottomTabBar v-if="!photo" current="camera"/>
  </view>
</template>

<script setup>
import {ref} from 'vue'
import BottomTabBar from '../../components/BottomTabBar.vue'
import parrot from '../../assets/animals/pyrrhura_molinae.png'
import cameraSample from '../../assets/camera/bird-viewfinder-v2.png'
const modes=[{name:'AI 识别',icon:'✦'},{name:'植物识别',icon:'♧'},{name:'昆虫识别',icon:'※'},{name:'更多',icon:'⌘'}]
const mode=ref('AI 识别');const torch=ref(false);const photo=ref('');const stage=ref('preview');const selected=ref(0)
const results=[{name:'凤头鹰',latin:'Accipiter trivirgatus',score:94},{name:'松雀鹰',latin:'Accipiter virgatus',score:81},{name:'灰脸鵟鹰',latin:'Butastur indicus',score:67}]
const choose=sourceType=>uni.chooseMedia({count:1,mediaType:['image'],sourceType:[sourceType],success:({tempFiles})=>{photo.value=tempFiles[0]?.tempFilePath||'';stage.value='preview'}})
const identify=()=>{stage.value='analysing';setTimeout(()=>stage.value='results',1100)}
const reset=()=>{photo.value='';stage.value='preview';selected.value=0}
const submit=()=>uni.showToast({title:'观察记录已保存',icon:'success'})
const switchCamera=()=>uni.showToast({title:'已切换镜头',icon:'none'})
const openAtlas=()=>uni.reLaunch({url:'/pages/atlas/index'})
const goHome=()=>uni.reLaunch({url:'/pages/home/index'})
</script>

<style lang="scss" scoped>
.camera-page{min-height:100vh;padding-bottom:96rpx;background:#fff;color:#101713}.camera-header{height:245rpx;background:#fff}.header-row{height:125rpx;padding:0 32rpx;display:flex;align-items:center;justify-content:space-between}.header-row>text{font-size:32rpx;font-weight:800}.header-row button{color:#111}.close{font-size:48rpx;transform:translateY(-7rpx)}.header-row>view{display:flex;align-items:center;gap:28rpx}.help{width:38rpx;height:38rpx;border:3rpx solid #111;border-radius:50%;font-size:24rpx}.gallery-icon{position:relative;width:38rpx;height:34rpx;border:3rpx solid currentColor;border-radius:4rpx}.gallery-icon i:first-child{position:absolute;right:6rpx;top:5rpx;width:5rpx;height:5rpx;border:2rpx solid currentColor;border-radius:50%}.gallery-icon i:last-child{position:absolute;left:4rpx;right:4rpx;bottom:5rpx;height:13rpx;border-left:3rpx solid currentColor;border-bottom:3rpx solid currentColor;transform:skewY(-35deg)}.mode-tabs{height:100rpx;padding:0 25rpx;display:flex;align-items:end;justify-content:space-between}.mode-tabs>view{position:relative;height:72rpx;padding:0 16rpx;display:flex;align-items:flex-start;gap:8rpx;color:#373b38;font-size:22rpx;white-space:nowrap}.mode-tabs>view+view:before{content:'';position:absolute;left:-10rpx;top:5rpx;height:25rpx;border-left:1rpx solid #d9ddda}.mode-tabs .active{color:#1f6338;font-weight:800}.mode-tabs .active:after{content:'';position:absolute;left:10rpx;right:10rpx;bottom:0;height:5rpx;border-radius:5rpx;background:#347e49}.mode-tabs view>text:first-child{font-size:27rpx}
.viewfinder{position:relative;height:860rpx;overflow:hidden;background:#344a32}.live-image{position:absolute;inset:0;width:100%;height:100%}.viewfinder:after{content:'';position:absolute;inset:0;background:linear-gradient(rgba(0,0,0,.05),transparent 30%,rgba(0,0,0,.05))}.capture-note{position:absolute;z-index:4;left:50%;top:30rpx;transform:translateX(-50%);padding:12rpx 22rpx;border-radius:999rpx;color:#fff;background:rgba(34,37,31,.46);font-size:20rpx;white-space:nowrap;backdrop-filter:blur(8rpx)}.focus-frame{position:absolute;z-index:3;left:50rpx;right:50rpx;top:105rpx;bottom:105rpx}.focus-frame>i{position:absolute;width:58rpx;height:58rpx;border-color:#fff;border-style:solid}.focus-frame .tl{left:0;top:0;border-width:5rpx 0 0 5rpx;border-radius:28rpx 0 0 0}.focus-frame .tr{right:0;top:0;border-width:5rpx 5rpx 0 0;border-radius:0 28rpx 0 0}.focus-frame .bl{left:0;bottom:0;border-width:0 0 5rpx 5rpx;border-radius:0 0 0 28rpx}.focus-frame .br{right:0;bottom:0;border-width:0 5rpx 5rpx 0;border-radius:0 0 28rpx 0}.grid-line{position:absolute;opacity:.24;border-color:#fff;border-style:dashed}.v1,.v2{top:0;bottom:0;border-left-width:1rpx}.v1{left:33.33%}.v2{left:66.66%}.h1,.h2{left:0;right:0;border-top-width:1rpx}.h1{top:33.33%}.h2{top:66.66%}.zoom{position:absolute;z-index:4;left:50%;bottom:35rpx;transform:translateX(-50%);padding:5rpx;display:flex;align-items:center;border-radius:999rpx;color:#fff;background:rgba(27,30,25,.42);backdrop-filter:blur(8rpx)}.zoom text{width:57rpx;height:48rpx;display:flex;align-items:center;justify-content:center;font-size:18rpx}.zoom text.active{border-radius:50%;background:#347e49}.torch{position:absolute;z-index:4;right:24rpx;bottom:22rpx;width:70rpx;height:78rpx;border-radius:50%;display:flex;flex-direction:column;align-items:center;justify-content:center;color:#fff;background:rgba(35,37,31,.48);font-size:15rpx}.torch view{font-size:25rpx}.torch.active{background:#347e49}
.controls-sheet{position:relative;z-index:5;margin-top:-22rpx;min-height:550rpx;padding:22rpx 36rpx 130rpx;border-radius:34rpx 34rpx 0 0;background:#fff}.grabber{width:58rpx;height:7rpx;margin:0 auto 25rpx;border-radius:999rpx;background:#e8eae8}.tips-card{height:180rpx;padding:22rpx;display:grid;grid-template-columns:1fr 1fr;border-radius:28rpx;background:linear-gradient(135deg,#fafafa,#fff);box-shadow:0 10rpx 35rpx rgba(35,53,41,.05)}.atlas-promo{display:flex;align-items:center;border-right:1rpx solid #eceeec}.mini-cards{position:relative;width:95rpx;height:120rpx}.mini-cards image{position:absolute;z-index:3;right:0;top:0;width:76rpx;height:110rpx;border-radius:8rpx;background:#f1f0e7;transform:rotate(7deg)}.mini-cards i{position:absolute;width:72rpx;height:105rpx;border-radius:8rpx;background:#eeeade;transform:rotate(-9deg)}.mini-cards i:last-child{left:10rpx;transform:rotate(-2deg)}.atlas-promo>view:nth-child(2){margin-left:12rpx}.atlas-promo text{display:block}.atlas-promo text:first-child{color:#777d78;font-size:16rpx}.atlas-promo text:last-child{margin-top:12rpx;font-size:22rpx;font-weight:800}.atlas-promo button{margin-left:12rpx;width:42rpx;height:42rpx;border-radius:50%;color:#307747;background:#e8f0e8;font-size:29rpx}.tips{padding-left:25rpx}.tips text{display:block;margin-bottom:12rpx;color:#707671;font-size:16rpx}.tips text:first-child{margin-bottom:18rpx;color:#1b2b22;font-size:21rpx;font-weight:800}.capture-controls{height:190rpx;display:grid;grid-template-columns:1fr 1.2fr 1fr;align-items:center;text-align:center}.capture-controls>view{display:flex;flex-direction:column;align-items:center;color:#555b57;font-size:17rpx}.round{width:72rpx;height:72rpx;margin-bottom:9rpx;border:1rpx solid #e4e7e4;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#fff;box-shadow:0 6rpx 18rpx rgba(35,52,40,.07)}.round.gallery-icon{position:relative}.round.gallery-icon i:first-child{right:19rpx;top:17rpx}.round.gallery-icon i:last-child{left:15rpx;right:15rpx;bottom:17rpx}.switch{font-size:38rpx}.shutter{width:108rpx;height:108rpx;border:3rpx solid #2e7142;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#fff}.shutter i{width:84rpx;height:84rpx;border-radius:50%;background:linear-gradient(145deg,#3b834d,#286d3d)}
.preview-header{height:120rpx;padding:0 30rpx;display:flex;align-items:center;justify-content:space-between}.preview-header>text{font-size:28rpx;font-weight:800}.preview-header button:first-child{font-size:50rpx}.preview-header button:last-child{color:#2f7745;font-size:20rpx}.preview-image{width:100%;height:760rpx}.result-sheet{position:relative;margin-top:-30rpx;min-height:420rpx;padding:36rpx 30rpx;border-radius:34rpx 34rpx 0 0;background:#fff}.quality{padding:25rpx;border-radius:22rpx;background:#f2f7f1}.quality view{font-size:24rpx;font-weight:800}.quality view i{display:inline-block;width:12rpx;height:12rpx;margin-right:10rpx;border-radius:50%;background:#3b8b50}.quality>text{display:block;margin-top:8rpx;color:#717872;font-size:19rpx}.identify{width:100%;height:82rpx;margin-top:25rpx;border-radius:22rpx;color:#fff;background:#347c48;font-size:24rpx;font-weight:800}.analysing{text-align:center;padding:50rpx}.analysing i{display:block;width:55rpx;height:55rpx;margin:0 auto 20rpx;border:5rpx solid #dce7dd;border-top-color:#367d49;border-radius:50%;animation:spin .8s linear infinite}.analysing text{display:block}.analysing text:nth-child(2){font-size:24rpx;font-weight:800}.analysing text:last-child{margin-top:8rpx;color:#777;font-size:18rpx}.results>text{font-size:28rpx;font-weight:800}.results>view{margin-top:13rpx;padding:17rpx;display:flex;align-items:center;border:2rpx solid #e8ebe8;border-radius:18rpx}.results>view.active{border-color:#3a844d;background:#f4f8f3}.results b{width:38rpx;height:38rpx;margin-right:13rpx;border-radius:50%;display:flex;align-items:center;justify-content:center;background:#e6efe5;color:#347d48}.results view view{flex:1}.results view view text{display:block}.results view view text:first-child{font-size:22rpx;font-weight:800}.results view view text:last-child{color:#657069;font-size:16rpx;font-style:italic}.results strong{color:#347d48}@keyframes spin{to{transform:rotate(360deg)}}
/* #ifdef H5 */
@media(min-width:700px){.camera-page{width:440px;margin:0 auto}}
/* #endif */
</style>
