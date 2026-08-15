const API_ROOT = '/api/v1/missions'

function request(path, method = 'GET', data) {
  const token = uni.getStorageSync('access_token') || uni.getStorageSync('token')
  return new Promise((resolve, reject) => uni.request({
    url: `${API_ROOT}${path}`,
    method,
    data,
    header: token ? { Authorization: `Bearer ${token}` } : {},
    success: response => response.statusCode >= 200 && response.statusCode < 300
      ? resolve(response.data)
      : reject(Object.assign(new Error(response.data?.detail || '自然任务服务暂不可用'), { statusCode: response.statusCode })),
    fail: reject,
  }))
}

export const missionApi = {
  home: (tab = 'active', category = 'all') => request(`/home?tab=${tab}&category=${category}`),
  detail: id => request(`/${id}`),
  join: id => request(`/${id}/join`, 'POST'),
}
