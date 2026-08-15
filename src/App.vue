<script>
export default {
  onLaunch() {
    console.info('Earth Atlas launched')
  },
}
</script>

<style lang="scss">
@import './styles/tokens.scss';

page {
  min-height: 100%;
  background: $canvas;
  color: $ink;
  font-family: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Noto Sans CJK SC', 'Segoe UI', sans-serif;
  -webkit-font-smoothing: antialiased;
}

view, text, image, scroll-view, button, input, textarea { box-sizing: border-box; }
button { margin: 0; padding: 0; background: transparent; line-height: inherit; }
button::after { border: 0; }

.page { min-height: 100vh; padding: 0 28rpx calc(150rpx + env(safe-area-inset-bottom)); background: $canvas; }
.safe-top { padding-top: calc(26rpx + env(safe-area-inset-top)); }
.eyebrow { display: block; color: $moss; font-size: 20rpx; font-weight: 800; letter-spacing: 4rpx; }
.display-title { display: block; font-family: Georgia, 'Noto Serif SC', serif; font-size: 56rpx; font-weight: 500; line-height: 1.15; letter-spacing: -2rpx; }
.section-title { display: block; font-family: Georgia, 'Noto Serif SC', serif; font-size: 38rpx; font-weight: 600; }
.muted { color: $muted; }
.card { border: 1rpx solid rgba(48,72,53,.08); border-radius: 30rpx; background: #fff; box-shadow: 0 12rpx 36rpx rgba(29,50,34,.055); }
.primary-btn { min-height: 92rpx; border-radius: 25rpx; display: flex; align-items: center; justify-content: center; color: #fff; background: $forest; font-size: 27rpx; font-weight: 800; box-shadow: 0 14rpx 30rpx rgba(40,98,60,.2); }

/* H5 desktop preview keeps the mobile product at a realistic width. */
/* #ifdef H5 */
@media (min-width: 700px) {
  body { background: #e5eae1; }
  uni-app { display: block; width: 440px; min-height: 100vh; margin: 0 auto; overflow: hidden; background: $canvas; box-shadow: 0 0 70px rgba(20,40,25,.13); }
  .uni-tabbar-bottom .uni-tabbar { left: 50% !important; width: 440px !important; transform: translateX(-50%); }
}
/* #endif */
</style>
