<template>
  <div class="missions-page">
    <div class="page-header">
      <h2>Missions</h2>
      <button class="btn btn-primary" @click="showAddModal = true">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
        New Mission
      </button>
    </div>

    <div class="missions-grid">
      <div v-for="mission in missions" :key="mission.id" class="mission-card card">
        <div class="mission-header">
          <div class="mission-icon" :style="{ background: mission.color || '#E8F5E9' }">
            <svg v-if="mission.type === 'observation'" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#2E7D32" stroke-width="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>
            <svg v-else-if="mission.type === 'species'" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#2E7D32" stroke-width="2"><path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/></svg>
            <svg v-else width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="#2E7D32" stroke-width="2"><polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"/></svg>
          </div>
          <span class="badge badge-green" v-if="mission.active">Active</span>
          <span class="badge badge-gray" v-else>Inactive</span>
        </div>
        <h3 class="mission-title">{{ mission.title }}</h3>
        <p class="mission-desc">{{ mission.description }}</p>
        <div class="mission-meta">
          <span>{{ mission.completions || 0 }} completions</span>
          <span>{{ mission.points || 0 }} XP</span>
        </div>
        <div class="mission-progress">
          <div class="progress-bar">
            <div class="progress-fill" :style="{ width: (mission.progress || 0) + '%' }"></div>
          </div>
          <span class="progress-text">{{ mission.progress || 0 }}%</span>
        </div>
      </div>
    </div>

    <div v-if="showAddModal" class="modal-overlay" @click.self="showAddModal = false">
      <div class="modal-content">
        <div class="modal-header">
          <h3>Create Mission</h3>
          <button class="modal-close" @click="showAddModal = false">&times;</button>
        </div>
        <form @submit.prevent="addMission">
          <div class="form-group">
            <label>Title</label>
            <input v-model="newMission.title" class="form-input" required />
          </div>
          <div class="form-group">
            <label>Description</label>
            <textarea v-model="newMission.description" class="form-input" rows="3" required></textarea>
          </div>
          <div class="form-group">
            <label>Type</label>
            <select v-model="newMission.type" class="form-input">
              <option value="observation">Observation</option>
              <option value="species">Species</option>
              <option value="challenge">Challenge</option>
            </select>
          </div>
          <div class="form-group">
            <label>XP Reward</label>
            <input v-model.number="newMission.points" type="number" class="form-input" />
          </div>
          <div class="form-group">
            <label>Target Count</label>
            <input v-model.number="newMission.target" type="number" class="form-input" />
          </div>
          <div style="display:flex;gap:8px;justify-content:flex-end">
            <button type="button" class="btn btn-outline" @click="showAddModal = false">Cancel</button>
            <button type="submit" class="btn btn-primary">Create Mission</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'

const missions = ref([])
const showAddModal = ref(false)
const newMission = ref({ title: '', description: '', type: 'observation', points: 100, target: 10 })

async function addMission() {
  try {
    await api.post('/missions', newMission.value)
    showAddModal.value = false
    fetchMissions()
  } catch (e) {
    alert('Error: ' + e.message)
  }
}

async function fetchMissions() {
  try {
    const data = await api.get('/missions')
    missions.value = data.items || data || []
  } catch {
    missions.value = [
      { id: 1, title: 'Rainforest Explorer', description: 'Document 20 species in tropical rainforest biomes', type: 'observation', active: true, completions: 48, points: 500, progress: 65, color: '#E8F5E9' },
      { id: 2, title: 'Big Cat Tracker', description: 'Identify and photograph 5 different big cat species', type: 'species', active: true, completions: 12, points: 750, progress: 30, color: '#FFF3E0' },
      { id: 3, title: 'Coral Reef Survey', description: 'Map 50 coral species in your local reef', type: 'challenge', active: true, completions: 23, points: 1000, progress: 45, color: '#E3F2FD' },
      { id: 4, title: 'Bird Watcher', description: 'Record observations of 30 different bird species', type: 'observation', active: false, completions: 67, points: 300, progress: 100, color: '#F3E5F5' },
    ]
  }
}

onMounted(fetchMissions)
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

.missions-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 16px;
}

.card {
  background: var(--card-bg);
  border-radius: var(--radius-lg);
  padding: 20px;
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--border-color);
}

.mission-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 12px;
}

.mission-icon {
  width: 40px;
  height: 40px;
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.mission-title {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 8px;
}

.mission-desc {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.5;
  margin-bottom: 12px;
}

.mission-meta {
  display: flex;
  gap: 16px;
  font-size: 12px;
  color: var(--text-secondary);
  margin-bottom: 12px;
}

.mission-progress {
  display: flex;
  align-items: center;
  gap: 10px;
}

.progress-bar {
  flex: 1;
  height: 6px;
  background: #e2e8f0;
  border-radius: 3px;
  overflow: hidden;
}

.progress-fill {
  height: 100%;
  background: var(--primary);
  border-radius: 3px;
  transition: width 0.3s;
}

.progress-text {
  font-size: 12px;
  font-weight: 600;
  color: var(--primary);
  min-width: 36px;
}
</style>
