<template>
  <view class="tab-shell">
    <view class="tabbar">
      <view v-for="item in leftTabs" :key="item.key" :class="['tab-item',{active:current===item.key}]" @tap="go(item)">
        <image :src="current===item.key?item.activeIcon:item.icon" mode="aspectFit" />
        <text>{{item.label}}</text>
      </view>
      <view class="camera-slot" @tap="go(cameraTab)">
        <view :class="['camera-button',{active:current==='camera'}]"><view class="native-camera"><i/></view></view>
      </view>
      <view v-for="item in rightTabs" :key="item.key" :class="['tab-item',{active:current===item.key}]" @tap="go(item)">
        <image :src="current===item.key?item.activeIcon:item.icon" mode="aspectFit" />
        <text>{{item.label}}</text>
      </view>
    </view>
  </view>
</template>

<script setup>
import {onMounted} from 'vue'
import exploreIcon from '../assets/tabbar/explore.svg';import exploreActive from '../assets/tabbar/explore-active.svg'
import atlasIcon from '../assets/tabbar/atlas.svg';import atlasActive from '../assets/tabbar/atlas-active.svg'
import communityIcon from '../assets/tabbar/community.svg';import communityActive from '../assets/tabbar/community-active.svg'
import profileIcon from '../assets/tabbar/profile.svg';import profileActive from '../assets/tabbar/profile-active.svg'
defineProps({current:{type:String,default:''}})
const leftTabs=[{key:'explore',label:'探索',url:'/pages/home/index',icon:exploreIcon,activeIcon:exploreActive},{key:'atlas',label:'图鉴',url:'/pages/atlas/index',icon:atlasIcon,activeIcon:atlasActive}]
const cameraTab={key:'camera',url:'/pages/observe/index'}
const rightTabs=[{key:'community',label:'社区',url:'/pages/community/index',icon:communityIcon,activeIcon:communityActive},{key:'profile',label:'我的',url:'/pages/profile/index',icon:profileIcon,activeIcon:profileActive}]
onMounted(()=>uni.hideTabBar({animation:false,fail:()=>{}}))
const go=item=>uni.reLaunch({url:item.url})
</script>

<style lang="scss" scoped>
.tab-shell{position:fixed;z-index:100;left:0;right:0;bottom:0;height:96rpx;padding:0 env(safe-area-inset-bottom);pointer-events:none}
.tabbar{position:relative;height:100%;display:grid;grid-template-columns:repeat(5,1fr);align-items:end;border:1rpx solid rgba(30,55,36,.07);border-radius:34rpx 34rpx 0 0;background:#fff;box-shadow:0 -8rpx 34rpx rgba(29,48,35,.10);backdrop-filter:blur(22rpx);pointer-events:auto}
.tab-item,.camera-slot{position:relative;height:96rpx;padding-bottom:9rpx;display:flex;flex-direction:column;align-items:center;justify-content:flex-end;color:#707271;font-size:17rpx;font-weight:500;line-height:1}.tab-item.active,.camera-slot.active{color:#398f51;font-weight:700}
.tab-item image{width:37rpx;height:37rpx;margin-bottom:6rpx}
.camera-slot{padding-bottom:0}.camera-button{position:absolute;left:50%;top:-32rpx;width:108rpx;height:108rpx;transform:translateX(-50%);border:9rpx solid #fff;border-radius:50%;display:flex;align-items:center;justify-content:center;background:linear-gradient(145deg,#409b58,#2f8246);box-shadow:0}.camera-button:after{content:'';position:absolute;inset:0;border-radius:50%;box-shadow:inset 0 2rpx 2rpx rgba(255,255,255,.28)}.native-camera{position:relative;z-index:1;width:49rpx;height:35rpx;border:4rpx solid #fff;border-radius:7rpx}.native-camera:before{content:'';position:absolute;left:9rpx;top:-11rpx;width:21rpx;height:10rpx;border-radius:5rpx 5rpx 0 0;background:#fff}.native-camera:after{content:'';position:absolute;right:5rpx;top:5rpx;width:4rpx;height:4rpx;border-radius:50%;background:#fff}.native-camera i{position:absolute;left:13rpx;top:7rpx;width:13rpx;height:13rpx;border:4rpx solid #fff;border-radius:50%}
/* #ifdef H5 */
@media(min-width:700px){.tab-shell{left:50%;right:auto;width:440px;height:3rem;transform:translateX(-50%);padding:0 env(safe-area-inset-bottom)}.camera-button{top:-1rem;width:3.375rem;height:3.375rem;border-width:.28125rem}.tabbar{border-width:.03125rem;border-radius:1.0625rem 1.0625rem 0 0;box-shadow:0 -.25rem 1.0625rem rgba(29,48,35,.1);backdrop-filter:blur(.6875rem)}}
/* #endif */
</style>
