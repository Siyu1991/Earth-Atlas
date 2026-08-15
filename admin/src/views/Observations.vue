<template>
  <div class="observations-page">
    <div class="page-header">
      <h2>{{ t('observations.heading') }}</h2>
      <div class="header-stats">
        <span class="stat-pill pending">{{ t('observations.pending', { count: pendingCount }) }}</span>
      </div>
    </div>

    <DataTable :columns="columns" :data="observations" :search-placeholder="t('observations.search')">
      <template #image="{ row }">
        <div class="obs-image" v-if="row.image_url">
          <img :src="row.image_url" alt="Observation" />
        </div>
        <span v-else class="no-image">{{ t('observations.noImage') }}</span>
      </template>
      <template #confidence="{ value }">
        <div class="confidence-bar">
          <div class="confidence-fill" :style="{ width: (value || 0) + '%', background: getConfidenceColor(value) }"></div>
          <span class="confidence-text">{{ value || 0 }}%</span>
        </div>
      </template>
      <template #status="{ value }">
        <span :class="'badge badge-' + getObsStatusColor(value)">{{ statusLabel(value || 'pending') }}</span>
      </template>
      <template #actions="{ row }">
        <div class="action-btns" v-if="row.status !== 'approved' && row.status !== 'rejected'">
          <button class="btn btn-sm btn-primary" @click.stop="approve(row)">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="20 6 9 17 4 12"/></svg>
          </button>
          <button class="btn btn-sm btn-danger" @click.stop="reject(row)">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg>
          </button>
        </div>
      </template>
    </DataTable>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import api from '../api'
import DataTable from '../components/DataTable.vue'
import { useLocale } from '../composables/useLocale'

const { t } = useLocale()
const observations = ref([])

const pendingCount = computed(() => observations.value.filter(o => o.status === 'pending' || !o.status).length)

const columns = computed(() => [
  { key: 'image', label: t('observations.image'), sortable: false }, { key: 'user_name', label: t('observations.user') },
  { key: 'species_name', label: t('observations.species') }, { key: 'location', label: t('observations.location') },
  { key: 'date', label: t('observations.date') }, { key: 'confidence', label: t('observations.confidence') },
  { key: 'status', label: t('observations.status') }, { key: 'actions', label: t('observations.actions'), sortable: false },
])

function statusLabel(status) { return t(`common.status.${status}`) }

function getConfidenceColor(val) {
  if (val >= 80) return '#2E7D32'
  if (val >= 50) return '#F57C00'
  return '#D32F2F'
}

function getObsStatusColor(status) {
  const map = { approved: 'green', rejected: 'red', pending: 'yellow' }
  return map[status] || 'gray'
}

async function approve(row) {
  try {
    await api.patch(`/observations/${row.id}/approve`)
    row.status = 'approved'
  } catch (e) {
    alert(t('common.error', { message: e.message }))
  }
}

async function reject(row) {
  try {
    await api.patch(`/observations/${row.id}/reject`)
    row.status = 'rejected'
  } catch (e) {
    alert(t('common.error', { message: e.message }))
  }
}

onMounted(async () => {
  try {
    const data = await api.get('/observations?limit=100')
    observations.value = data.items || data || []
  } catch {
    observations.value = [
      { id: 1, user_name: 'maria_naturalist', species_name: 'Panthera leo', location: 'Serengeti, Tanzania', date: '2026-06-18', confidence: 95, status: 'approved', image_url: '' },
      { id: 2, user_name: 'john_explorer', species_name: 'Ara macao', location: 'Manu, Peru', date: '2026-06-19', confidence: 78, status: 'pending', image_url: '' },
      { id: 3, user_name: 'anna_biologist', species_name: 'Dendrobates tinctorius', location: 'Kaw, Guyana', date: '2026-06-20', confidence: 88, status: 'pending', image_url: '' },
      { id: 4, user_name: 'peter_wildlife', species_name: 'Amorphophallus titanum', location: 'Sumatra, Indonesia', date: '2026-06-17', confidence: 62, status: 'pending', image_url: '' },
      { id: 5, user_name: 'maria_naturalist', species_name: 'Rafflesia arnoldii', location: 'Borneo', date: '2026-06-16', confidence: 91, status: 'approved', image_url: '' },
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
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 13px;
  font-weight: 600;
}

.stat-pill.pending {
  background: var(--warning-light);
  color: var(--warning);
}

.obs-image img {
  width: 48px;
  height: 48px;
  border-radius: 6px;
  object-fit: cover;
}

.no-image {
  color: var(--text-secondary);
  font-size: 12px;
}

.confidence-bar {
  width: 100px;
  height: 6px;
  background: #e2e8f0;
  border-radius: 3px;
  position: relative;
  overflow: hidden;
}

.confidence-fill {
  height: 100%;
  border-radius: 3px;
}

.confidence-text {
  font-size: 12px;
  font-weight: 600;
  margin-left: 8px;
}

.action-btns {
  display: flex;
  gap: 4px;
}
</style>
