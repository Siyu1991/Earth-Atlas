const readEnv = name => String(import.meta.env?.[name] || '').trim()

export const mapConfig = Object.freeze({
  provider: readEnv('VITE_MAP_PROVIDER') || 'baidu',
  h5Ak: readEnv('VITE_BAIDU_MAP_H5_AK'),
  miniProgramAk: readEnv('VITE_BAIDU_MAP_MP_AK'),
  h5StyleId: readEnv('VITE_BAIDU_MAP_H5_STYLE_ID'),
  appNativeEnabled: readEnv('VITE_BAIDU_MAP_APP_ENABLED') === 'true',
})

export function getMapPlatform() {
  let platform = 'h5'
  // #ifdef MP-WEIXIN
  platform = 'mp-weixin'
  // #endif
  // #ifdef APP-PLUS
  platform = 'app'
  // #endif
  return platform
}

export function getMapRenderer() {
  const platform = getMapPlatform()
  if (platform === 'h5') return mapConfig.provider === 'baidu' && mapConfig.h5Ak ? 'baidu-h5' : 'fallback'
  if (platform === 'mp-weixin') return 'uni-native'
  if (platform === 'app') return mapConfig.appNativeEnabled ? 'uni-native' : 'fallback'
  return 'fallback'
}
