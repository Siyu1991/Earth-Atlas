<template>
  <div class="users-page">
    <div class="page-header">
      <h2>{{ t('users.heading') }}</h2>
      <div class="header-stats">
        <span class="stat-pill">{{ t('users.count', { count: users.length }) }}</span>
      </div>
    </div>

    <DataTable :columns="columns" :data="users" :search-placeholder="t('users.search')">
      <template #level="{ value }">
        <span class="level-badge">Lv.{{ value || 1 }}</span>
      </template>
      <template #status="{ row }">
        <span :class="'badge badge-' + (row.is_active !== false ? 'green' : 'red')">
          {{ row.is_active !== false ? t('users.active') : t('users.banned') }}
        </span>
      </template>
      <template #actions="{ row }">
        <div class="action-btns">
          <button class="btn btn-sm btn-outline" @click.stop="toggleBan(row)">
            {{ row.is_active !== false ? t('users.ban') : t('users.unban') }}
          </button>
        </div>
      </template>
    </DataTable>
  </div>
</template>

<script setup>
import { computed, ref, onMounted } from 'vue'
import api from '../api'
import DataTable from '../components/DataTable.vue'
import { useLocale } from '../composables/useLocale'

const { t } = useLocale()
const users = ref([])

const columns = computed(() => [
  { key: 'username', label: t('users.username') }, { key: 'email', label: t('users.email') },
  { key: 'level', label: t('users.level') }, { key: 'xp', label: t('users.xp') },
  { key: 'total_observations', label: t('users.observations') }, { key: 'status', label: t('users.status') },
  { key: 'actions', label: t('users.actions'), sortable: false },
])

async function toggleBan(user) {
  try {
    await api.patch(`/users/${user.id}/ban`)
    user.is_active = user.is_active === false ? true : false
  } catch (e) {
    alert(t('common.error', { message: e.message }))
  }
}

onMounted(async () => {
  try {
    const data = await api.get('/users?limit=100')
    users.value = data.items || data || []
  } catch {
    users.value = [
      { id: 1, username: 'maria_naturalist', email: 'maria@example.com', level: 12, xp: 4500, total_observations: 234, is_active: true },
      { id: 2, username: 'john_explorer', email: 'john@example.com', level: 8, xp: 2800, total_observations: 156, is_active: true },
      { id: 3, username: 'bot_spam', email: 'spam@example.com', level: 1, xp: 10, total_observations: 2, is_active: false },
      { id: 4, username: 'anna_biologist', email: 'anna@example.com', level: 15, xp: 7200, total_observations: 412, is_active: true },
      { id: 5, username: 'peter_wildlife', email: 'peter@example.com', level: 5, xp: 1200, total_observations: 78, is_active: true },
    ]
  }
})
</script>

<style scoped>
.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.page-header h2 {
  font-size: 20px;
  font-weight: 700;
}

.stat-pill {
  background: var(--primary-bg);
  color: var(--primary);
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
}

.level-badge {
  background: #FFF3E0;
  color: #E65100;
  padding: 2px 8px;
  border-radius: 4px;
  font-size: 12px;
  font-weight: 600;
}

.action-btns {
  display: flex;
  gap: 6px;
}
</style>
