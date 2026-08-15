export const COORDINATE_SYSTEM = Object.freeze({
  WGS84: 'wgs84',
  GCJ02: 'gcj02',
  BD09: 'bd09',
})

const PI = Math.PI
const AXIS = 6378245.0
const ECCENTRICITY = 0.006693421622965943
const X_PI = PI * 3000.0 / 180.0

export function createPoint(latitude, longitude, coordinateSystem = COORDINATE_SYSTEM.WGS84) {
  const lat = Number(latitude)
  const lng = Number(longitude)
  if (!Number.isFinite(lat) || !Number.isFinite(lng) || lat < -90 || lat > 90 || lng < -180 || lng > 180) {
    throw new TypeError('地图坐标无效')
  }
  return { latitude: lat, longitude: lng, coordinateSystem }
}

export function convertPoint(point, targetSystem) {
  const source = createPoint(point.latitude, point.longitude, point.coordinateSystem || COORDINATE_SYSTEM.WGS84)
  if (source.coordinateSystem === targetSystem) return { ...source }

  if (source.coordinateSystem === COORDINATE_SYSTEM.WGS84 && targetSystem === COORDINATE_SYSTEM.GCJ02) return wgs84ToGcj02(source)
  if (source.coordinateSystem === COORDINATE_SYSTEM.GCJ02 && targetSystem === COORDINATE_SYSTEM.WGS84) return gcj02ToWgs84(source)
  if (source.coordinateSystem === COORDINATE_SYSTEM.GCJ02 && targetSystem === COORDINATE_SYSTEM.BD09) return gcj02ToBd09(source)
  if (source.coordinateSystem === COORDINATE_SYSTEM.BD09 && targetSystem === COORDINATE_SYSTEM.GCJ02) return bd09ToGcj02(source)
  if (source.coordinateSystem === COORDINATE_SYSTEM.WGS84 && targetSystem === COORDINATE_SYSTEM.BD09) return gcj02ToBd09(wgs84ToGcj02(source))
  if (source.coordinateSystem === COORDINATE_SYSTEM.BD09 && targetSystem === COORDINATE_SYSTEM.WGS84) return gcj02ToWgs84(bd09ToGcj02(source))
  throw new Error(`不支持从 ${source.coordinateSystem} 转换到 ${targetSystem}`)
}

export function distanceMeters(first, second) {
  const a = convertPoint(first, COORDINATE_SYSTEM.WGS84)
  const b = convertPoint(second, COORDINATE_SYSTEM.WGS84)
  const lat1 = a.latitude * PI / 180
  const lat2 = b.latitude * PI / 180
  const deltaLat = (b.latitude - a.latitude) * PI / 180
  const deltaLng = (b.longitude - a.longitude) * PI / 180
  const value = Math.sin(deltaLat / 2) ** 2 + Math.cos(lat1) * Math.cos(lat2) * Math.sin(deltaLng / 2) ** 2
  return 6371008.8 * 2 * Math.atan2(Math.sqrt(value), Math.sqrt(1 - value))
}

export function obscurePoint(point, accuracyMeters = 1000) {
  const source = convertPoint(point, COORDINATE_SYSTEM.WGS84)
  const grid = Math.max(50, Number(accuracyMeters) || 1000)
  const latStep = grid / 111320
  const lngStep = grid / (111320 * Math.max(Math.cos(source.latitude * PI / 180), 0.01))
  return createPoint(
    Math.round(source.latitude / latStep) * latStep,
    Math.round(source.longitude / lngStep) * lngStep,
    COORDINATE_SYSTEM.WGS84,
  )
}

function outOfChina(latitude, longitude) {
  return longitude < 72.004 || longitude > 137.8347 || latitude < 0.8293 || latitude > 55.8271
}

function transformLatitude(x, y) {
  let result = -100 + 2 * x + 3 * y + .2 * y * y + .1 * x * y + .2 * Math.sqrt(Math.abs(x))
  result += (20 * Math.sin(6 * x * PI) + 20 * Math.sin(2 * x * PI)) * 2 / 3
  result += (20 * Math.sin(y * PI) + 40 * Math.sin(y / 3 * PI)) * 2 / 3
  result += (160 * Math.sin(y / 12 * PI) + 320 * Math.sin(y * PI / 30)) * 2 / 3
  return result
}

function transformLongitude(x, y) {
  let result = 300 + x + 2 * y + .1 * x * x + .1 * x * y + .1 * Math.sqrt(Math.abs(x))
  result += (20 * Math.sin(6 * x * PI) + 20 * Math.sin(2 * x * PI)) * 2 / 3
  result += (20 * Math.sin(x * PI) + 40 * Math.sin(x / 3 * PI)) * 2 / 3
  result += (150 * Math.sin(x / 12 * PI) + 300 * Math.sin(x / 30 * PI)) * 2 / 3
  return result
}

function wgs84ToGcj02(point) {
  if (outOfChina(point.latitude, point.longitude)) return createPoint(point.latitude, point.longitude, COORDINATE_SYSTEM.GCJ02)
  let deltaLat = transformLatitude(point.longitude - 105, point.latitude - 35)
  let deltaLng = transformLongitude(point.longitude - 105, point.latitude - 35)
  const radLat = point.latitude / 180 * PI
  let magic = Math.sin(radLat)
  magic = 1 - ECCENTRICITY * magic * magic
  const sqrtMagic = Math.sqrt(magic)
  deltaLat = deltaLat * 180 / ((AXIS * (1 - ECCENTRICITY)) / (magic * sqrtMagic) * PI)
  deltaLng = deltaLng * 180 / (AXIS / sqrtMagic * Math.cos(radLat) * PI)
  return createPoint(point.latitude + deltaLat, point.longitude + deltaLng, COORDINATE_SYSTEM.GCJ02)
}

function gcj02ToWgs84(point) {
  if (outOfChina(point.latitude, point.longitude)) return createPoint(point.latitude, point.longitude, COORDINATE_SYSTEM.WGS84)
  const converted = wgs84ToGcj02(createPoint(point.latitude, point.longitude, COORDINATE_SYSTEM.WGS84))
  return createPoint(point.latitude * 2 - converted.latitude, point.longitude * 2 - converted.longitude, COORDINATE_SYSTEM.WGS84)
}

function gcj02ToBd09(point) {
  const x = point.longitude
  const y = point.latitude
  const radius = Math.sqrt(x * x + y * y) + .00002 * Math.sin(y * X_PI)
  const theta = Math.atan2(y, x) + .000003 * Math.cos(x * X_PI)
  return createPoint(radius * Math.sin(theta) + .006, radius * Math.cos(theta) + .0065, COORDINATE_SYSTEM.BD09)
}

function bd09ToGcj02(point) {
  const x = point.longitude - .0065
  const y = point.latitude - .006
  const radius = Math.sqrt(x * x + y * y) - .00002 * Math.sin(y * X_PI)
  const theta = Math.atan2(y, x) - .000003 * Math.cos(x * X_PI)
  return createPoint(radius * Math.sin(theta), radius * Math.cos(theta), COORDINATE_SYSTEM.GCJ02)
}
