<template>
  <div class="achievements-page">
    <div class="page-header">
      <h2>{{ t('achievements.heading') }}</h2>
      <button class="btn btn-primary" @click="showAddModal = true">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><line x1="12" y1="5" x2="12" y2="19"/><line x1="5" y1="12" x2="19" y2="12"/></svg>
        {{ t('achievements.new') }}
      </button>
    </div>

    <div class="achievements-grid">
      <div v-for="ach in achievements" :key="ach.id" class="achievement-card card">
        <div class="ach-icon" :style="{ background: ach.bg || '#E8F5E9', color: ach.color || '#2E7D32' }">
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <circle cx="12" cy="8" r="7"/>
            <polyline points="8.21 13.89 7 23 12 20 17 23 15.79 13.88"/>
          </svg>
        </div>
        <h3 class="ach-title">{{ ach.title }}</h3>
        <p class="ach-desc">{{ ach.description }}</p>
        <div class="ach-footer">
          <span class="ach-points">{{ ach.points }} XP</span>
          <span class="ach-rarity" :class="'rarity-' + ach.rarity">{{ t(`rarity.${ach.rarity}`) }}</span>
        </div>
        <div class="ach-earned">
          {{ t('achievements.earned', { count: ach.earned_count || 0 }) }}
        </div>
      </div>
    </div>

    <div v-if="showAddModal" class="modal-overlay" @click.self="showAddModal = false">
      <div class="modal-content">
        <div class="modal-header">
          <h3>{{ t('achievements.create') }}</h3>
          <button class="modal-close" @click="showAddModal = false">&times;</button>
        </div>
        <form @submit.prevent="addAchievement">
          <div class="form-group">
            <label>{{ t('achievements.title') }}</label>
            <input v-model="newAch.title" class="form-input" required />
          </div>
          <div class="form-group">
            <label>{{ t('achievements.description') }}</label>
            <textarea v-model="newAch.description" class="form-input" rows="3" required></textarea>
          </div>
          <div class="form-group">
            <label>{{ t('achievements.points') }}</label>
            <input v-model.number="newAch.points" type="number" class="form-input" />
          </div>
          <div class="form-group">
            <label>{{ t('achievements.rarity') }}</label>
            <select v-model="newAch.rarity" class="form-input">
              <option value="common">{{ t('rarity.common') }}</option>
              <option value="uncommon">{{ t('rarity.uncommon') }}</option>
              <option value="rare">{{ t('rarity.rare') }}</option>
              <option value="epic">{{ t('rarity.epic') }}</option>
              <option value="legendary">{{ t('rarity.legendary') }}</option>
            </select>
          </div>
          <div class="form-group">
            <label>{{ t('achievements.requirement') }}</label>
            <input v-model="newAch.requirement" class="form-input" :placeholder="t('achievements.requirementPlaceholder')" />
          </div>
          <div style="display:flex;gap:8px;justify-content:flex-end">
            <button type="button" class="btn btn-outline" @click="showAddModal = false">{{ t('common.cancel') }}</button>
            <button type="submit" class="btn btn-primary">{{ t('achievements.create') }}</button>
          </div>
        </form>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'
import { useLocale } from '../composables/useLocale'

const { t } = useLocale()
const achievements = ref([])
const showAddModal = ref(false)
const newAch = ref({ title: '', description: '', points: 100, rarity: 'common', requirement: '' })

const rarityColors = {
  common: { bg: '#ECEFF1', color: '#546E7A' },
  uncommon: { bg: '#E8F5E9', color: '#2E7D32' },
  rare: { bg: '#E3F2FD', color: '#1565C0' },
  epic: { bg: '#F3E5F5', color: '#7B1FA2' },
  legendary: { bg: '#FFF8E1', color: '#F57F17' },
}

async function addAchievement() {
  try {
    await api.post('/achievements', newAch.value)
    showAddModal.value = false
    fetchAchievements()
  } catch (e) {
    alert(t('common.error', { message: e.message }))
  }
}

async function fetchAchievements() {
  try {
    const data = await api.get('/achievements')
    achievements.value = (data.items || data || []).map(a => ({
      ...a,
      bg: rarityColors[a.rarity]?.bg || '#ECEFF1',
      color: rarityColors[a.rarity]?.color || '#546E7A',
    }))
  } catch {
    achievements.value = [
      { id: 1, title: 'First Sighting', description: 'Submit your first observation', points: 50, rarity: 'common', earned_count: 3891, bg: '#ECEFF1', color: '#546E7A' },
      { id: 2, title: 'Species Hunter', description: 'Document 50 different species', points: 500, rarity: 'uncommon', earned_count: 234, bg: '#E8F5E9', color: '#2E7D32' },
      { id: 3, title: 'Eagle Eye', description: 'Achieve 95%+ confidence on 20 observations', points: 750, rarity: 'rare', earned_count: 67, bg: '#E3F2FD', color: '#1565C0' },
      { id: 4, title: 'Biome Master', description: 'Explore all 5 major biomes', points: 1500, rarity: 'epic', earned_count: 12, bg: '#F3E5F5', color: '#7B1FA2' },
      { id: 5, title: 'Guardian of Nature', description: 'Reach level 25 and contribute 500+ observations', points: 5000, rarity: 'legendary', earned_count: 3, bg: '#FFF8E1', color: '#F57F17' },
    ]
  }
}

onMounted(fetchAchievements)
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

.achievements-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.card {
  background: var(--card-bg);
  border-radius: var(--radius-lg);
  padding: 24px;
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--border-color);
  text-align: center;
}

.ach-icon {
  width: 64px;
  height: 64px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  margin: 0 auto 16px;
}

.ach-title {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 8px;
}

.ach-desc {
  font-size: 13px;
  color: var(--text-secondary);
  line-height: 1.5;
  margin-bottom: 16px;
}

.ach-footer {
  display: flex;
  justify-content: center;
  gap: 12px;
  margin-bottom: 12px;
}

.ach-points {
  font-weight: 700;
  color: var(--primary);
}

.ach-rarity {
  font-size: 11px;
  font-weight: 600;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  padding: 2px 8px;
  border-radius: 4px;
}

.rarity-common { background: #ECEFF1; color: #546E7A; }
.rarity-uncommon { background: #E8F5E9; color: #2E7D32; }
.rarity-rare { background: #E3F2FD; color: #1565C0; }
.rarity-epic { background: #F3E5F5; color: #7B1FA2; }
.rarity-legendary { background: #FFF8E1; color: #F57F17; }

.ach-earned {
  font-size: 12px;
  color: var(--text-secondary);
}
</style>
