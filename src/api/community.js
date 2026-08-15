const API_ROOT = '/api/v1/community'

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
        else reject(Object.assign(new Error(response.data?.detail || '社区服务暂不可用'), { statusCode: response.statusCode }))
      },
      fail: reject,
    })
  })
}

export const communityApi = {
  home: () => request('/home'),
  feed: (type = 'discover', page = 1) => request(`/feed?feed_type=${type}&page=${page}&page_size=10`),
  post: (postId) => request(`/posts/${postId}`),
  topics: () => request('/topics?page=1&page_size=20'),
  events: () => request('/events?page=1&page_size=20'),
  event: (eventId) => request(`/events/${eventId}`),
  leaderboard: () => request('/leaderboard?scope=global&limit=20'),
  like: (postId, active) => request(`/posts/${postId}/like`, 'PUT', { active }),
  favorite: (postId, active) => request(`/posts/${postId}/favorite`, 'PUT', { active }),
  follow: (userId, active) => request(`/users/${userId}/follow`, 'PUT', { active }),
  comments: (postId) => request(`/posts/${postId}/comments`),
  comment: (postId, content, parentId = null) => request(`/posts/${postId}/comments`, 'POST', { content, parent_id: parentId }),
  share: (postId, channel = 'system') => request(`/posts/${postId}/share`, 'POST', { channel }),
  register: (eventId) => request(`/events/${eventId}/register`, 'POST'),
  cancelRegistration: (eventId) => request(`/events/${eventId}/register`, 'DELETE'),
  favoriteEvent: (eventId, active) => request(`/events/${eventId}/favorite`, 'PUT', { active }),
  inquireEvent: (eventId, content) => request(`/events/${eventId}/inquiries`, 'POST', { content }),
}
