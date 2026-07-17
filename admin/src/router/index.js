import { createRouter, createWebHistory } from 'vue-router'

const routes = [
  { path: '/login', name: 'Login', component: () => import('../views/Login.vue'), meta: { public: true } },
  {
    path: '/',
    component: () => import('../components/AdminLayout.vue'),
    children: [
      { path: '', name: 'Dashboard', component: () => import('../views/Dashboard.vue') },
      { path: 'species', name: 'Species', component: () => import('../views/Species.vue') },
      { path: 'species/:id', name: 'SpeciesDetail', component: () => import('../views/SpeciesDetail.vue') },
      { path: 'users', name: 'Users', component: () => import('../views/Users.vue') },
      { path: 'observations', name: 'Observations', component: () => import('../views/Observations.vue') },
      { path: 'missions', name: 'Missions', component: () => import('../views/Missions.vue') },
      { path: 'achievements', name: 'Achievements', component: () => import('../views/Achievements.vue') },
      { path: 'community', name: 'Community', component: () => import('../views/Community.vue') },
      { path: 'settings', name: 'Settings', component: () => import('../views/Settings.vue') },
    ],
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('admin_token')
  if (!to.meta.public && !token) {
    next('/login')
  } else {
    next()
  }
})

export default router
