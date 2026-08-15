import { COORDINATE_SYSTEM, convertPoint, createPoint, distanceMeters, obscurePoint } from './coordinates'
import { getMapPlatform, getMapRenderer, mapConfig } from './config'

function promisifyUni(method, options = {}) {
  return new Promise((resolve, reject) => method({ ...options, success: resolve, fail: reject }))
}

export const mapService = Object.freeze({
  config: mapConfig,
  platform: getMapPlatform,
  renderer: getMapRenderer,
  convertPoint,
  createPoint,
  distanceMeters,
  obscurePoint,

  async getCurrentLocation(options = {}) {
    const result = await promisifyUni(uni.getLocation, {
      type: 'wgs84',
      altitude: options.altitude !== false,
      geocode: options.geocode !== false,
      isHighAccuracy: options.highAccuracy !== false,
      highAccuracyExpireTime: options.timeout || 5000,
    })
    return {
      point: createPoint(result.latitude, result.longitude, COORDINATE_SYSTEM.WGS84),
      accuracy: result.accuracy == null ? null : Number(result.accuracy),
      altitude: result.altitude == null ? null : Number(result.altitude),
      address: result.address || null,
      raw: result,
    }
  },

  async chooseLocation(options = {}) {
    const result = await promisifyUni(uni.chooseLocation, options)
    const gcjPoint = createPoint(result.latitude, result.longitude, COORDINATE_SYSTEM.GCJ02)
    return {
      point: convertPoint(gcjPoint, COORDINATE_SYSTEM.WGS84),
      name: result.name || '',
      address: result.address || '',
      raw: result,
    }
  },

  async openExternalLocation(point, options = {}) {
    const gcjPoint = convertPoint(point, COORDINATE_SYSTEM.GCJ02)
    return promisifyUni(uni.openLocation, {
      latitude: gcjPoint.latitude,
      longitude: gcjPoint.longitude,
      name: options.name || '',
      address: options.address || '',
      scale: options.scale || 16,
    })
  },
})

export { COORDINATE_SYSTEM }
