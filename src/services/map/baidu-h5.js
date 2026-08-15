import { mapConfig } from './config'
import { COORDINATE_SYSTEM, convertPoint } from './coordinates'

let sdkPromise

export function loadBaiduH5Sdk() {
  if (typeof window === 'undefined') return Promise.reject(new Error('百度 H5 地图只能在浏览器中加载'))
  if (window.BMapGL) return Promise.resolve(window.BMapGL)
  if (!mapConfig.h5Ak) return Promise.reject(new Error('尚未配置 VITE_BAIDU_MAP_H5_AK'))
  if (sdkPromise) return sdkPromise

  sdkPromise = new Promise((resolve, reject) => {
    const callbackName = `__earthAtlasBaiduMapReady_${Date.now()}`
    const script = document.createElement('script')
    const timeout = window.setTimeout(() => finish(new Error('百度地图 SDK 加载超时')), 12000)

    function finish(error) {
      window.clearTimeout(timeout)
      delete window[callbackName]
      if (error) {
        sdkPromise = undefined
        script.remove()
        reject(error)
      } else resolve(window.BMapGL)
    }

    window[callbackName] = () => finish(window.BMapGL ? null : new Error('百度地图 SDK 未正确初始化'))
    script.async = true
    script.onerror = () => finish(new Error('百度地图 SDK 网络加载失败'))
    script.src = `https://api.map.baidu.com/api?v=1.0&type=webgl&ak=${encodeURIComponent(mapConfig.h5Ak)}&callback=${callbackName}`
    document.head.appendChild(script)
  })
  return sdkPromise
}

export async function createBaiduH5Map({ elementId, center, zoom = 15, markers = [], radiusMeters = 0, mapType = 'normal', onMarkerTap }) {
  const BMapGL = await loadBaiduH5Sdk()
  const mapCenter = convertPoint(center, COORDINATE_SYSTEM.BD09)
  const map = new BMapGL.Map(elementId)
  map.centerAndZoom(new BMapGL.Point(mapCenter.longitude, mapCenter.latitude), zoom)
  map.enableScrollWheelZoom(true)
  if (mapType === 'satellite' && window.BMAP_EARTH_MAP) map.setMapType(window.BMAP_EARTH_MAP)
  if (mapConfig.h5StyleId) map.setMapStyleV2({ styleId: mapConfig.h5StyleId })

  if (radiusMeters > 0) {
    map.addOverlay(new BMapGL.Circle(new BMapGL.Point(mapCenter.longitude, mapCenter.latitude), radiusMeters, {
      strokeColor: '#397748', strokeWeight: 1, strokeOpacity: .65, fillColor: '#6F9C72', fillOpacity: .13,
    }))
  }

  markers.forEach(item => {
    const point = convertPoint(item.point, COORDINATE_SYSTEM.BD09)
    const marker = new BMapGL.Marker(new BMapGL.Point(point.longitude, point.latitude), { title: item.title || '' })
    marker.addEventListener('click', () => onMarkerTap?.(item))
    map.addOverlay(marker)
  })
  return map
}

export function updateBaiduH5Map(map, center, zoom) {
  if (!map || !window.BMapGL) return
  const point = convertPoint(center, COORDINATE_SYSTEM.BD09)
  map.centerAndZoom(new window.BMapGL.Point(point.longitude, point.latitude), zoom)
}
