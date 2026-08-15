const API_ROOT = '/api/v1/observations'

function request(path) {
  const token = uni.getStorageSync('access_token') || uni.getStorageSync('token')
  return new Promise((resolve, reject) => {
    uni.request({
      url: `${API_ROOT}${path}`,
      method: 'GET',
      header: token ? { Authorization: `Bearer ${token}` } : {},
      success(response) {
        if (response.statusCode >= 200 && response.statusCode < 300) resolve(response.data)
        else reject(Object.assign(new Error(response.data?.detail || '附近观察服务暂不可用'), { statusCode: response.statusCode }))
      },
      fail: reject,
    })
  })
}

export const observationsApi = {
  nearby: (latitude, longitude, radiusKm = 1, limit = 30) => request(`/nearby?lat=${latitude}&lng=${longitude}&radius_km=${radiusKm}&limit=${limit}`),
}
