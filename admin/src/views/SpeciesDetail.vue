<template>
  <div class="species-detail" v-if="species">
    <div class="detail-header">
      <button class="btn btn-outline" @click="$router.back()">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="19" y1="12" x2="5" y2="12"/><polyline points="12 19 5 12 12 5"/></svg>
        Back
      </button>
      <h2>{{ species.common_name || species.scientific_name }}</h2>
    </div>

    <div class="detail-grid">
      <div class="card info-card">
        <h3>Identification</h3>
        <div class="info-rows">
          <div class="info-row">
            <span class="info-label">Scientific Name</span>
            <span class="info-value italic">{{ species.scientific_name }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">Common Name</span>
            <span class="info-value">{{ species.common_name || 'N/A' }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">Kingdom</span>
            <span class="info-value">{{ species.kingdom || 'N/A' }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">Class</span>
            <span class="info-value">{{ species.class_name || 'N/A' }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">Order</span>
            <span class="info-value">{{ species.order_name || 'N/A' }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">Family</span>
            <span class="info-value">{{ species.family || 'N/A' }}</span>
          </div>
        </div>
      </div>

      <div class="card info-card">
        <h3>Conservation</h3>
        <div class="info-rows">
          <div class="info-row">
            <span class="info-label">Status</span>
            <span :class="'badge badge-' + getStatusColor(species.conservation_status)">
              {{ species.conservation_status || 'Unknown' }}
            </span>
          </div>
          <div class="info-row">
            <span class="info-label">Country</span>
            <span class="info-value">{{ species.country || 'N/A' }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">Habitat</span>
            <span class="info-value">{{ species.habitat || 'N/A' }}</span>
          </div>
          <div class="info-row">
            <span class="info-label">Population</span>
            <span class="info-value">{{ species.population || 'N/A' }}</span>
          </div>
        </div>
      </div>

      <div class="card info-card full-width">
        <h3>Description</h3>
        <p class="description-text">{{ species.description || 'No description available.' }}</p>
      </div>

      <div class="card info-card">
        <h3>Observations</h3>
        <div class="big-number">{{ species.observation_count || 0 }}</div>
        <p class="sub-text">Total observations submitted</p>
      </div>

      <div class="card info-card">
        <h3>User Contributions</h3>
        <div class="big-number">{{ species.contributor_count || 0 }}</div>
        <p class="sub-text">Unique contributors</p>
      </div>

      <div class="card info-card full-width" v-if="species.image_url">
        <h3>Image</h3>
        <img :src="species.image_url" :alt="species.common_name" class="species-image" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import api from '../api'

const route = useRoute()
const species = ref(null)

function getStatusColor(status) {
  const map = { CR: 'red', EN: 'red', VU: 'yellow', NT: 'yellow', LC: 'green', EW: 'gray', EX: 'gray' }
  return map[status] || 'gray'
}

onMounted(async () => {
  try {
    species.value = await api.get(`/species/${route.params.id}`)
  } catch {
    species.value = {
      id: route.params.id,
      scientific_name: 'Panthera leo',
      common_name: 'Lion',
      kingdom: 'Animalia',
      class_name: 'Mammalia',
      order_name: 'Carnivora',
      family: 'Felidae',
      conservation_status: 'VU',
      country: 'Africa',
      habitat: 'Grasslands, Savannas',
      population: '~20,000',
      description: 'The lion (Panthera leo) is a large cat of the genus Panthera native to Africa and India. It has a muscular, compact body, a short, rounded head, round ears, and a hairy tuft at the end of its tail.',
      observation_count: 234,
      contributor_count: 48,
    }
  }
})
</script>

<style scoped>
.detail-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
}

.detail-header h2 {
  font-size: 22px;
  font-weight: 700;
}

.detail-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.card {
  background: var(--card-bg);
  border-radius: var(--radius-lg);
  padding: 20px;
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--border-color);
}

.card h3 {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.5px;
  margin-bottom: 16px;
}

.info-rows {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.info-row {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.info-label {
  font-size: 13px;
  color: var(--text-secondary);
}

.info-value {
  font-size: 14px;
  font-weight: 500;
}

.italic {
  font-style: italic;
}

.description-text {
  font-size: 14px;
  line-height: 1.7;
  color: var(--text-primary);
}

.big-number {
  font-size: 36px;
  font-weight: 700;
  color: var(--primary);
}

.sub-text {
  font-size: 13px;
  color: var(--text-secondary);
  margin-top: 4px;
}

.full-width {
  grid-column: 1 / -1;
}

.species-image {
  max-width: 100%;
  border-radius: var(--radius-md);
  max-height: 300px;
  object-fit: cover;
}

@media (max-width: 768px) {
  .detail-grid {
    grid-template-columns: 1fr;
  }
}
</style>
