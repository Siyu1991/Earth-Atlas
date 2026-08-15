<template>
  <header class="topbar">
    <div class="topbar-left">
      <h1 class="page-title">{{ pageTitle }}</h1>
    </div>
    <div class="topbar-right">
      <div class="language-toggle" role="group" aria-label="Language">
        <button :class="{ active: locale === 'zh-CN' }" @click="setLocale('zh-CN')">中文</button>
        <button :class="{ active: locale === 'en' }" @click="setLocale('en')">EN</button>
      </div>
      <div class="user-info">
        <div class="user-avatar">
          <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>
        </div>
        <span class="user-name">{{ user?.email || t('common.admin') }}</span>
      </div>
    </div>
  </header>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute } from 'vue-router'
import { useAuth } from '../composables/useAuth'
import { useLocale } from '../composables/useLocale'

const route = useRoute()
const { user } = useAuth()
const { locale, t, setLocale } = useLocale()

const pageTitle = computed(() => {
  const titleKeys = {
    Dashboard: 'title.dashboard',
    Species: 'title.species',
    SpeciesDetail: 'title.speciesDetail',
    Users: 'title.users',
    Observations: 'title.observations',
    Missions: 'title.missions',
    Achievements: 'title.achievements',
    Community: 'title.community',
    Settings: 'title.settings',
  }
  return t(titleKeys[route.name] || 'title.dashboard')
})
</script>

<style scoped>
.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 16px 24px;
  background: var(--card-bg);
  border-bottom: 1px solid var(--border-color);
  box-shadow: var(--shadow-sm);
}

.page-title {
  font-size: 20px;
  font-weight: 700;
  color: var(--text-primary);
}

.topbar-right {
  display: flex;
  align-items: center;
  gap: 16px;
}

.language-toggle {
  display: flex;
  padding: 3px;
  border: 1px solid var(--border-color);
  border-radius: 18px;
  background: #f3f6f8;
}

.language-toggle button {
  padding: 4px 10px;
  border-radius: 14px;
  background: transparent;
  color: var(--text-secondary);
  font-size: 12px;
}

.language-toggle button.active {
  background: white;
  color: var(--primary);
  box-shadow: var(--shadow-sm);
  font-weight: 700;
}

.user-info {
  display: flex;
  align-items: center;
  gap: 8px;
}

.user-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--primary-bg);
  color: var(--primary);
  display: flex;
  align-items: center;
  justify-content: center;
}

.user-name {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
}
</style>
