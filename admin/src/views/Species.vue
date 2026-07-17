<template>
  <div class="species-page">
    <div class="page-header">
      <h2>Species Database</h2>
      <button class="btn btn-primary" @click="showAddModal = true">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
        Add Species
      </button>
    </div>

    <DataTable :columns="columns" :data="speciesList" @row-click="goToDetail" search-placeholder="Search species...">
      <template #conservation_status="{ value }">
        <span :class="'badge badge-' + getStatusColor(value)">{{ value || 'Unknown' }}</span>
      </template>
      <template #observation_count="{ value }">
        <span class="obs-count">{{ value || 0 }}</span>
      </template>
    </DataTable>

    <div v-if="showAddModal" class="modal-overlay" @click.self="showAddModal = false">
      <div class="modal-content">
        <div class="modal-header">
          <h3>Add New Species</h3>
          <button class="modal-close" @click="showAddModal = false">&times;</button>
        </div>
        <form @submit.prevent="addSpecies">
          <div class="form-group">
            <label>Scientific Name</label>
            <input v-model="newSpecies.scientific_name" class="form-input" required />
          </div>
          <div class="form-group">
            <label>Common Name</label>
            <input v-model="newSpecies.common_name" class="form-input" />
          </div>
          <div class="form-group">
            <label>Kingdom</label>
            <select v-model="newSpecies.kingdom" class="form-input">
              <option value="Animalia">Animalia</option>
              <option value="Plantae">Plantae</option>
              <option value="Fungi">Fungi</option>
              <option value="Protozoa">Protozoa</option>
              <option value="Chromista">Chromista</option>
            </select>
          </div>
          <div class="form-group">
            <label>Conservation Status</label>
            <select v-model="newSpecies.conservation_status" class="form-input">
              <option value="LC">Least Concern</option>
              <option value="NT">Near Threatened</option>
              <option value="VU">Vulnerable</option>
              <option value="EN">Endangered</option>
              <option value="CR">Critically Endangered</option>
              <option value="EW">Extinct in Wild</option>
              <option value="EX">Extinct</option>
            </select>
          </div>
          <div class="form-group">
            <label>Country</label>
            <input v-model="newSpecies.country" class="form-input" />
          </div>
          <div class="form-group">
            <label>Description</label>
            <textarea v-model="newSpecies.description" class="form-input" rows="3"></textarea>
          </div>
          <div style="display:flex;gap:8px;justify-content:flex-end">
            <button type="button" class="btn btn-outline" @click="showAddModal = false">Cancel</button>
            <button type="submit" class="btn btn-primary">Add Species</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import api from '../api'
import DataTable from '../components/DataTable.vue'

const router = useRouter()
const speciesList = ref([])
const showAddModal = ref(false)
const newSpecies = ref({ scientific_name: '', common_name: '', kingdom: 'Animalia', conservation_status: 'LC', country: '', description: '' })

const columns = [
  { key: 'scientific_name', label: 'Scientific Name' },
  { key: 'common_name', label: 'Common Name' },
  { key: 'kingdom', label: 'Kingdom' },
  { key: 'conservation_status', label: 'Status' },
  { key: 'observation_count', label: 'Observations' },
]

function getStatusColor(status) {
  const map = { CR: 'red', EN: 'red', VU: 'yellow', NT: 'yellow', LC: 'green', EW: 'gray', EX: 'gray' }
  return map[status] || 'gray'
}

function goToDetail(row) {
  router.push(`/species/${row.id}`)
}

async function addSpecies() {
  try {
    await api.post('/species', newSpecies.value)
    showAddModal.value = false
    fetchSpecies()
  } catch (e) {
    alert('Error: ' + e.message)
  }
}

async function fetchSpecies() {
  try {
    const data = await api.get('/species?limit=100')
    speciesList.value = data.items || data || []
  } catch {
    speciesList.value = [
      { id: 1, scientific_name: 'Panthera leo', common_name: 'Lion', kingdom: 'Animalia', conservation_status: 'VU', observation_count: 234 },
      { id: 2, scientific_name: 'Dendrobates tinctorius', common_name: 'Dyeing Poison Dart Frog', kingdom: 'Animalia', conservation_status: 'LC', observation_count: 156 },
      { id: 3, scientific_name: 'Amorphophallus titanum', common_name: 'Titan Arum', kingdom: 'Plantae', conservation_status: 'EN', observation_count: 45 },
      { id: 4, scientific_name: 'Ara macao', common_name: 'Scarlet Macaw', kingdom: 'Animalia', conservation_status: 'LC', observation_count: 189 },
      { id: 5, scientific_name: 'Rafflesia arnoldii', common_name: 'Corpse Flower', kingdom: 'Plantae', conservation_status: 'EN', observation_count: 32 },
    ]
  }
}

onMounted(fetchSpecies)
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

.obs-count {
  font-weight: 600;
  color: var(--primary);
}
</style>
