import { ref, computed } from 'vue'
import api from '../api'
import router from '../router'

const user = ref(null)
const token = ref(localStorage.getItem('admin_token') || '')

const isLoggedIn = computed(() => !!token.value)

async function login(email, password) {
  const res = await api.post('/auth/login', { email, password })
  if (!res.user?.is_admin) {
    throw new Error('该账号没有管理员权限')
  }
  token.value = res.access_token || res.token
  localStorage.setItem('admin_token', token.value)
  user.value = res.user
  router.push('/')
}

async function fetchUser() {
  try {
    user.value = await api.get('/auth/me')
    if (!user.value?.is_admin) {
      logout()
    }
  } catch {
    user.value = null
  }
}

function logout() {
  token.value = ''
  user.value = null
  localStorage.removeItem('admin_token')
  router.push('/login')
}

export function useAuth() {
  return { user, token, isLoggedIn, login, fetchUser, logout }
}
