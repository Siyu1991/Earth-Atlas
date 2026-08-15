<template>
  <view class="header safe-top">
    <view class="brand"><view class="brand__mark">◎</view><text>地球图鉴</text></view>
    <button class="header__action" aria-label="通知">○<view class="header__dot" /></button>
  </view>
</template>

<style lang="scss" scoped>
@import '../styles/tokens.scss';
.header { height: 106rpx; display: flex; align-items: center; justify-content: space-between; }
.brand { display: flex; align-items: center; gap: 14rpx; font-size: 30rpx; font-weight: 800; }
.brand__mark { width: 42rpx; height: 42rpx; border: 2rpx solid $forest; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: $forest; font-size: 24rpx; }
.header__action { position: relative; width: 64rpx; height: 64rpx; display: flex; align-items: center; justify-content: center; color: $ink; font-size: 38rpx; }
.header__dot { position: absolute; top: 10rpx; right: 9rpx; width: 12rpx; height: 12rpx; border: 3rpx solid $canvas; border-radius: 50%; background: $success; }
</style>
