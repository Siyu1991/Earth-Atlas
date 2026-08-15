const API_ROOT = '/api/v1'

function request(path, method = 'GET', data) {
  const token = uni.getStorageSync('access_token') || uni.getStorageSync('token')
  return new Promise((resolve, reject) => {
    uni.request({
      url: `${API_ROOT}${path}`,
      method,
      data,
      header: token ? { Authorization: `Bearer ${token}` } : {},
      success(response) {
        if (response.statusCode >= 200 && response.statusCode < 300) resolve(response.data)
        else reject(Object.assign(new Error(response.data?.detail || '观察者资料暂不可用'), { statusCode: response.statusCode }))
      },
      fail: reject,
    })
  })
}

export const usersApi = {
  me: () => request('/users/me'),
  profile: (userId) => request(`/users/${userId}/profile`),
  follow: (userId, active) => request(`/community/users/${userId}/follow`, 'PUT', { active }),
  messages: (userId) => request(`/community/messages/${userId}`),
  sendMessage: (userId, content) => request(`/community/users/${userId}/messages`, 'POST', { content }),
}
