<template>
  <div class="species-page">
    <div class="page-header">
      <div>
        <h2>{{ t('species.heading') }}</h2>
        <p>{{ t('species.subtitle', { total }) }}</p>
      </div>
      <button class="btn btn-primary" @click="showAddModal = true">{{ t('species.add') }}</button>
    </div>

    <div class="card filters">
      <input v-model="filters.search" class="form-input" :placeholder="t('species.searchPlaceholder')" @keyup.enter="loadSpecies(1)" />
      <select v-model="filters.kingdom" class="form-input" @change="loadSpecies(1)">
        <option value="">{{ t('species.allKingdoms') }}</option>
        <option value="Animalia">{{ t('species.animalia') }}</option>
        <option value="Plantae">{{ t('species.plantae') }}</option>
        <option value="Fungi">{{ t('species.fungi') }}</option>
      </select>
      <label class="checkbox-filter"><input v-model="filters.below30" type="checkbox" @change="loadSpecies(1)" />{{ t('species.onlyBelow30') }}</label>
      <button class="btn btn-outline" @click="loadSpecies(1)">{{ t('species.query') }}</button>
    </div>

    <div v-if="error" class="error-banner">{{ error }}</div>
    <div class="card table-card">
      <div v-if="loading" class="empty-state">{{ t('species.loading') }}</div>
      <table v-else class="species-table">
        <thead><tr><th>{{ t('species.column.species') }}</th><th>{{ t('species.column.taxonomy') }}</th><th>{{ t('species.column.conservation') }}</th><th>{{ t('species.column.images') }}</th><th>{{ t('species.column.enrichment') }}</th><th></th></tr></thead>
        <tbody>
          <tr v-for="item in speciesList" :key="item.id" @click="goToDetail(item)">
            <td><strong>{{ item.common_name_zh || item.common_name }}</strong><span class="scientific">{{ item.scientific_name }}</span></td>
            <td>{{ item.kingdom }}<span class="category">{{ item.category || '' }}</span></td>
            <td><span :class="`badge badge-${statusColor(item.conservation_status)}`">{{ item.conservation_status }}</span></td>
            <td><span :class="['image-count', { low: item.image_count < 30 }]">{{ item.image_count }} / 30+</span><span class="local-count">{{ t('species.local', { count: item.local_image_count }) }}</span></td>
            <td><span :class="item.image_count >= 30 ? 'ready' : 'pending'">{{ item.image_count >= 30 ? t('species.reviewable') : t('species.needsImages') }}</span></td>
            <td><button class="btn btn-sm btn-outline">{{ t('common.manage') }}</button></td>
          </tr>
          <tr v-if="!speciesList.length"><td colspan="6" class="empty-state">{{ t('species.empty') }}</td></tr>
        </tbody>
      </table>
    </div>

    <div class="pagination">
      <button class="btn btn-outline" :disabled="page <= 1" @click="loadSpecies(page - 1)">{{ t('common.previous') }}</button>
      <span>{{ t('species.page', { page, pages: pageCount }) }}</span>
      <button class="btn btn-outline" :disabled="page >= pageCount" @click="loadSpecies(page + 1)">{{ t('common.next') }}</button>
    </div>

    <div v-if="showAddModal" class="modal-overlay" @click.self="showAddModal = false">
      <div class="modal-content">
        <div class="modal-header"><h3>{{ t('species.add') }}</h3><button class="modal-close" @click="showAddModal = false">&times;</button></div>
        <form @submit.prevent="addSpecies">
          <div class="form-grid">
            <div class="form-group"><label>{{ t('species.scientificName') }}</label><input v-model="newSpecies.scientific_name" class="form-input" required /></div>
            <div class="form-group"><label>{{ t('species.englishName') }}</label><input v-model="newSpecies.common_name" class="form-input" required /></div>
            <div class="form-group"><label>{{ t('species.chineseName') }}</label><input v-model="newSpecies.common_name_zh" class="form-input" /></div>
            <div class="form-group"><label>{{ t('species.kingdom') }}</label><select v-model="newSpecies.kingdom" class="form-input"><option>Animalia</option><option>Plantae</option><option>Fungi</option></select></div>
            <div class="form-group"><label>{{ t('detail.conservation') }}</label><select v-model="newSpecies.conservation_status" class="form-input"><option v-for="s in statuses" :key="s">{{ s }}</option></select></div>
          </div>
          <div class="form-group"><label>{{ t('species.description') }}</label><textarea v-model="newSpecies.description" rows="4" class="form-input"></textarea></div>
          <div class="modal-actions"><button type="button" class="btn btn-outline" @click="showAddModal = false">{{ t('common.cancel') }}</button><button class="btn btn-primary" :disabled="saving">{{ saving ? t('common.saving') : t('common.save') }}</button></div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import { useLocale } from '../composables/useLocale'

const { t } = useLocale()
const router = useRouter()
const speciesList = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = 30
const loading = ref(false)
const saving = ref(false)
const error = ref('')
const showAddModal = ref(false)
const filters = reactive({ search: '', kingdom: '', below30: true })
const statuses = ['DD', 'LC', 'NT', 'VU', 'EN', 'CR', 'EW', 'EX']
const newSpecies = reactive({ scientific_name: '', common_name: '', common_name_zh: '', kingdom: 'Animalia', conservation_status: 'DD', description: '' })
const pageCount = computed(() => Math.max(1, Math.ceil(total.value / pageSize)))

function statusColor(value) { return ['CR', 'EN'].includes(value) ? 'red' : ['VU', 'NT'].includes(value) ? 'yellow' : value === 'LC' ? 'green' : 'gray' }
function goToDetail(item) { router.push(`/species/${item.id}`) }

async function loadSpecies(nextPage = page.value) {
  loading.value = true
  error.value = ''
  page.value = nextPage
  const params = new URLSearchParams({ page: String(nextPage), page_size: String(pageSize) })
  if (filters.search.trim()) params.set('search', filters.search.trim())
  if (filters.kingdom) params.set('kingdom', filters.kingdom)
  if (filters.below30) params.set('below_image_count', '30')
  try {
    const data = await api.get(`/admin/species?${params}`)
    speciesList.value = data.items
    total.value = data.total
  } catch (e) {
    error.value = t('species.loadFailed', { message: e.message })
    speciesList.value = []
  } finally { loading.value = false }
}

async function addSpecies() {
  saving.value = true
  error.value = ''
  try {
    const created = await api.post('/admin/species', { ...newSpecies })
    showAddModal.value = false
    router.push(`/species/${created.id}`)
  } catch (e) { error.value = t('species.createFailed', { message: e.message }) }
  finally { saving.value = false }
}

onMounted(() => loadSpecies(1))
</script>

<style scoped>
.page-header{display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:20px}.page-header h2{font-size:24px}.page-header p{color:var(--text-secondary);font-size:13px;margin-top:4px}.filters{display:grid;grid-template-columns:minmax(260px,1fr) 160px auto auto;gap:12px;align-items:center;padding:16px;margin-bottom:16px}.checkbox-filter{display:flex;align-items:center;gap:8px;font-size:13px;color:var(--text-secondary);white-space:nowrap}.table-card{overflow:hidden}.species-table{width:100%;border-collapse:collapse}.species-table th{padding:12px 16px;text-align:left;font-size:12px;color:var(--text-secondary);background:#f8fafc}.species-table td{padding:13px 16px;border-top:1px solid var(--border-color);font-size:13px}.species-table tbody tr{cursor:pointer}.species-table tbody tr:hover{background:#f7fbf7}.scientific,.local-count,.category{display:block;color:var(--text-secondary);font-size:12px}.scientific{font-style:italic}.image-count{font-weight:700;color:var(--success)}.image-count.low{color:var(--warning)}.ready{color:var(--success)}.pending{color:var(--warning)}.pagination{display:flex;justify-content:flex-end;align-items:center;gap:14px;margin-top:16px;font-size:13px}.pagination button:disabled{opacity:.45;cursor:not-allowed}.modal-content{max-width:700px}.form-grid{display:grid;grid-template-columns:1fr 1fr;gap:0 16px}.modal-actions{display:flex;justify-content:flex-end;gap:8px}.error-banner{margin-bottom:12px}@media(max-width:900px){.filters{grid-template-columns:1fr}.species-table{min-width:760px}.table-card{overflow:auto}.form-grid{grid-template-columns:1fr}}
</style>
