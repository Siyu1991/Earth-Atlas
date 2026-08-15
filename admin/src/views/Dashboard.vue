<template>
  <div class="dashboard">
    <div class="page-title">
      <h2>{{ t('dashboard.heading') }}</h2>
      <p>{{ t('dashboard.subtitle') }}</p>
    </div>
    <div v-if="error" class="error-banner">{{ error }}</div>
    <div class="stats-grid">
      <div v-for="stat in stats" :key="stat.key" class="stat-card">
        <div class="stat-value">{{ stat.value }}</div>
        <div class="stat-label">{{ stat.label }}</div>
        <div class="stat-note">{{ stat.note }}</div>
      </div>
    </div>
    <div class="dashboard-grid">
      <div class="card panel">
        <h3>{{ t('dashboard.kingdoms') }}</h3>
        <div v-for="item in kingdomRows" :key="item.name" class="bar-row">
          <span>{{ item.name }}</span>
          <div class="track"><div class="fill" :style="{ width: item.percent + '%' }"></div></div>
          <strong>{{ item.value }}</strong>
        </div>
      </div>
      <div class="card panel action-panel">
        <h3>{{ t('dashboard.todo') }}</h3>
        <router-link to="/species" class="action-row"><span>{{ t('dashboard.below30') }}</span><strong>{{ data.species_below_30_images || 0 }}</strong></router-link>
        <router-link to="/species" class="action-row"><span>{{ t('dashboard.pendingEnrichment') }}</span><strong>{{ data.pending_enrichment || 0 }}</strong></router-link>
        <router-link to="/observations" class="action-row"><span>{{ t('dashboard.observations') }}</span><strong>{{ data.total_observations || 0 }}</strong></router-link>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import api from '../api'
import { useLocale } from '../composables/useLocale'

const { t } = useLocale()
const data = reactive({})
const error = ref('')
const stats = computed(() => [
  { key: 'species', label: t('dashboard.totalSpecies'), value: Number(data.total_species || 0).toLocaleString(), note: t('dashboard.totalSpeciesNote') },
  { key: 'images', label: t('dashboard.localImages'), value: Number(data.local_images || 0).toLocaleString(), note: t('dashboard.localImagesNote') },
  { key: 'below30', label: t('dashboard.below30'), value: Number(data.species_below_30_images || 0).toLocaleString(), note: t('dashboard.below30Note') },
  { key: 'users', label: t('dashboard.totalUsers'), value: Number(data.total_users || 0).toLocaleString(), note: t('dashboard.totalUsersNote') },
])
const kingdomRows = computed(() => {
  const rows = Object.entries(data.species_by_kingdom || {}).map(([name, value]) => ({ name, value }))
  const max = Math.max(1, ...rows.map(item => item.value))
  return rows.map(item => ({ ...item, percent: Math.round(item.value / max * 100) }))
})

onMounted(async () => {
  try { Object.assign(data, await api.get('/admin/dashboard')) }
  catch (e) { error.value = t('dashboard.loadFailed', { message: e.message }) }
})
</script>

<style scoped>
.page-title{margin-bottom:20px}.page-title h2{font-size:24px}.page-title p{color:var(--text-secondary);font-size:13px}.stats-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin-bottom:20px}.stat-card{background:white;border:1px solid var(--border-color);border-radius:12px;padding:20px}.stat-value{font-size:30px;font-weight:800;color:var(--primary)}.stat-label{font-weight:700}.stat-note{font-size:12px;color:var(--text-secondary);margin-top:4px}.dashboard-grid{display:grid;grid-template-columns:1.3fr 1fr;gap:20px}.panel{padding:20px}.panel h3{margin-bottom:18px}.bar-row{display:grid;grid-template-columns:100px 1fr 50px;gap:12px;align-items:center;margin:14px 0;font-size:13px}.track{height:12px;background:#edf2f7;border-radius:8px;overflow:hidden}.fill{height:100%;background:linear-gradient(90deg,var(--primary-light),var(--primary));border-radius:8px}.action-row{display:flex;justify-content:space-between;padding:14px 0;border-bottom:1px solid var(--border-color);font-size:14px}.action-row:hover{color:var(--primary)}.action-row strong{font-size:18px}@media(max-width:1000px){.stats-grid{grid-template-columns:1fr 1fr}.dashboard-grid{grid-template-columns:1fr}}@media(max-width:600px){.stats-grid{grid-template-columns:1fr}}
</style>
