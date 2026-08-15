<template>
  <view class="species">
    <view class="species__hero">
      <image class="species__fallback" :src="image" mode="aspectFit" />

      <button class="species__back" aria-label="返回" @tap="back">‹</button>
      <view class="species__title">
        <text class="eyebrow">物种档案</text>
        <text>{{ name }}</text>
        <text>Pyrrhura molinae</text>
      </view>
    </view>

    <view class="species__body">
      <view class="species__status card">
        <view><text>LC</text><text>无危</text></view>
        <view><text>鸟纲</text><text>分类</text></view>
        <view><text>南美洲</text><text>主要分布</text></view>
      </view>

      <view class="species__section">
        <text class="section-title">认识这个物种</text>
        <text>小太阳鹦鹉是一种活跃、群居的小型鹦鹉，主要分布于南美洲中部的森林与林缘地区。</text>
      </view>

      <view class="species__section">
        <text class="section-title">识别特征</text>
        <view class="species__traits">
          <text>深色头冠</text><text>绿色翼羽</text><text>红褐色尾羽</text><text>浅色眼圈</text>
        </view>
      </view>

      <view class="species__section">
        <text class="section-title">分布与栖息地</text>
        <view class="species__map card">◎<text>南美洲中部 · 林地与灌丛</text></view>
      </view>

      <button class="primary-btn" @tap="observe">记录一次观察</button>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import image from '../../assets/animals/pyrrhura_molinae.png'

const name = ref('小太阳鹦鹉')
onLoad((query) => {
  if (query?.name) name.value = decodeURIComponent(query.name)
})

const back = () => uni.navigateBack()
const observe = () => uni.switchTab({ url: '/pages/observe/index' })
</script>

<style lang="scss" scoped>
@import '../../styles/tokens.scss';

.species { min-height: 100vh; background: $canvas; }
.species__hero { position: relative; height: 650rpx; overflow: hidden; background: #78927a; }
.species__fallback { position: absolute; inset: 0; width: 100%; height: 100%; background: linear-gradient(150deg, #d8e5d3, #8faf8d); }
.species__back {
  position: absolute;
  z-index: 4;
  left: 26rpx;
  top: calc(24rpx + env(safe-area-inset-top));
  width: 70rpx;
  height: 70rpx;
  border: 1rpx solid rgba(255, 255, 255, .20);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  background: rgba(10, 25, 16, .34);
  backdrop-filter: blur(10px);
  font-size: 54rpx;
}
.species__back:active { transform: scale(.96); }
.species__title { position: absolute; z-index: 3; left: 34rpx; right: 34rpx; bottom: 38rpx; color: #fff; pointer-events: none; }
.species__title > .eyebrow { color: #c8dfc4; }
.species__title > text:nth-child(2) { display: block; margin-top: 10rpx; font-family: Georgia, 'Noto Serif SC', serif; font-size: 52rpx; }
.species__title > text:last-child { display: block; margin-top: 5rpx; color: rgba(255, 255, 255, .65); font-family: Georgia, serif; font-size: 23rpx; font-style: italic; line-height: 1.2; padding-bottom: 2rpx; }
.species__body { padding: 0 28rpx 100rpx; }
.species__status { position: relative; z-index: 4; margin-top: -16rpx; padding: 25rpx 10rpx; display: flex; }
.species__status view { flex: 1; text-align: center; }
.species__status text { display: block; }
.species__status text:first-child { font-size: 25rpx; font-weight: 800; }
.species__status text:last-child { margin-top: 5rpx; color: $muted; font-size: 18rpx; }
.species__section { margin-top: 40rpx; }
.species__section > .section-title { margin-bottom: 15rpx; }
.species__section > text:last-child { color: $muted; font-size: 24rpx; line-height: 1.75; }
.species__traits { display: flex; flex-wrap: wrap; gap: 12rpx; }
.species__traits text { padding: 13rpx 19rpx; border: 1rpx solid $line; border-radius: 999rpx; background: #fff; color: $moss; font-size: 21rpx; }
.species__map { height: 250rpx; display: flex; flex-direction: column; align-items: center; justify-content: center; color: $forest; background: radial-gradient(circle, #dfeadb, #bccfb9); font-size: 80rpx; }
.species__map text { margin-top: 10rpx; font-size: 22rpx; font-weight: 700; }
.species .primary-btn { margin-top: 45rpx; }
</style>
