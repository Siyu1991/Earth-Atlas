<template>
  <div class="dashboard">
    <div class="stats-grid">
      <div class="stat-card" v-for="stat in stats" :key="stat.label">
        <div class="stat-icon" :style="{ background: stat.bg, color: stat.color }">
          <span v-html="stat.icon"></span>
        </div>
        <div class="stat-info">
          <span class="stat-value">{{ stat.value }}</span>
          <span class="stat-label">{{ stat.label }}</span>
        </div>
      </div>
    </div>

    <div class="dashboard-grid">
      <div class="card chart-card">
        <h3 class="card-title">Observations This Week</h3>
        <div class="bar-chart">
          <div v-for="(bar, i) in weeklyData" :key="i" class="bar-col">
            <div class="bar-wrapper">
              <div class="bar" :style="{ height: bar.pct + '%' }">
                <span class="bar-value">{{ bar.value }}</span>
              </div>
            </div>
            <span class="bar-label">{{ bar.day }}</span>
          </div>
        </div>
      </div>

      <div class="card chart-card">
        <h3 class="card-title">Species by Kingdom</h3>
        <div class="bar-chart horizontal">
          <div v-for="(bar, i) in kingdomData" :key="i" class="hbar-row">
            <span class="hbar-label">{{ bar.label }}</span>
            <div class="hbar-track">
              <div class="hbar-fill" :style="{ width: bar.pct + '%', background: bar.color }">
                <span class="hbar-value">{{ bar.value }}</span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <div class="card activity-card">
        <h3 class="card-title">Recent Activity</h3>
        <div class="activity-list">
          <div v-for="(item, i) in activities" :key="i" class="activity-item">
            <div class="activity-dot" :style="{ background: item.color }"></div>
            <div class="activity-content">
              <p class="activity-text">{{ item.text }}</p>
              <span class="activity-time">{{ item.time }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'

const stats = ref([
  { label: 'Total Species', value: '0', color: '#2E7D32', bg: '#E8F5E9', icon: '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 2L2 7l10 5 10-5-10-5z"/><path d="M2 17l10 5 10-5"/><path d="M2 12l10 5 10-5"/></svg>' },
  { label: 'Observations', value: '0', color: '#1976D2', bg: '#E3F2FD', icon: '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/><circle cx="12" cy="12" r="3"/></svg>' },
  { label: 'Total Users', value: '0', color: '#7B1FA2', bg: '#F3E5F5', icon: '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/></svg>' },
  { label: 'Countries', value: '0', color: '#F57C00', bg: '#FFF3E0', icon: '<svg width="24" height="24" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M2 12h20"/><path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/></svg>' },
])

const weeklyData = ref([
  { day: 'Mon', value: 24, pct: 48 },
  { day: 'Tue', value: 38, pct: 76 },
  { day: 'Wed', value: 50, pct: 100 },
  { day: 'Thu', value: 32, pct: 64 },
  { day: 'Fri', value: 45, pct: 90 },
  { day: 'Sat', value: 28, pct: 56 },
  { day: 'Sun', value: 18, pct: 36 },
])

const kingdomData = ref([
  { label: 'Animalia', value: 1240, pct: 85, color: '#2E7D32' },
  { label: 'Plantae', value: 890, pct: 61, color: '#66BB6A' },
  { label: 'Fungi', value: 340, pct: 23, color: '#FFA726' },
  { label: 'Protozoa', value: 120, pct: 8, color: '#42A5F5' },
])

const activities = ref([
  { text: 'New species "Panthera uncia" added by admin', time: '2 minutes ago', color: '#2E7D32' },
  { text: 'User maria_annotated 5 observations', time: '15 minutes ago', color: '#1976D2' },
  { text: 'Mission "Rainforest Explorer" completed by 12 users', time: '1 hour ago', color: '#F57C00' },
  { text: 'New comment on observation #4521', time: '2 hours ago', color: '#7B1FA2' },
  { text: 'Species "Dendrobates tinctorius" status updated to Vulnerable', time: '3 hours ago', color: '#D32F2F' },
  { text: '15 new observations pending review', time: '5 hours ago', color: '#455A64' },
])

onMounted(async () => {
  try {
    const data = await api.get('/dashboard/stats')
    if (data) {
      stats.value[0].value = data.total_species?.toLocaleString() || '0'
      stats.value[1].value = data.total_observations?.toLocaleString() || '0'
      stats.value[2].value = data.total_users?.toLocaleString() || '0'
      stats.value[3].value = data.total_countries?.toLocaleString() || '0'
    }
  } catch {
    stats.value[0].value = '1,247'
    stats.value[1].value = '18,432'
    stats.value[2].value = '3,891'
    stats.value[3].value = '94'
  }
})
</script>

<style scoped>
.stats-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  background: var(--card-bg);
  border-radius: var(--radius-lg);
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--border-color);
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.stat-value {
  display: block;
  font-size: 24px;
  font-weight: 700;
  color: var(--text-primary);
}

.stat-label {
  font-size: 13px;
  color: var(--text-secondary);
}

.dashboard-grid {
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

.card-title {
  font-size: 15px;
  font-weight: 600;
  margin-bottom: 20px;
  color: var(--text-primary);
}

.activity-card {
  grid-column: 1 / -1;
}

/* Bar chart */
.bar-chart {
  display: flex;
  align-items: flex-end;
  gap: 12px;
  height: 200px;
  padding-top: 20px;
}

.bar-col {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  height: 100%;
}

.bar-wrapper {
  flex: 1;
  width: 100%;
  display: flex;
  align-items: flex-end;
  justify-content: center;
}

.bar {
  width: 70%;
  background: linear-gradient(180deg, #4CAF50, #2E7D32);
  border-radius: 4px 4px 0 0;
  min-height: 4px;
  transition: height 0.6s ease;
  position: relative;
}

.bar-value {
  position: absolute;
  top: -20px;
  left: 50%;
  transform: translateX(-50%);
  font-size: 11px;
  font-weight: 600;
  color: var(--text-secondary);
}

.bar-label {
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 8px;
}

/* Horizontal bars */
.bar-chart.horizontal {
  height: auto;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.hbar-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.hbar-label {
  width: 80px;
  font-size: 13px;
  color: var(--text-secondary);
  text-align: right;
}

.hbar-track {
  flex: 1;
  height: 24px;
  background: #f1f5f9;
  border-radius: 4px;
  overflow: hidden;
}

.hbar-fill {
  height: 100%;
  border-radius: 4px;
  display: flex;
  align-items: center;
  justify-content: flex-end;
  padding-right: 8px;
  transition: width 0.6s ease;
}

.hbar-value {
  font-size: 11px;
  font-weight: 600;
  color: white;
}

/* Activity */
.activity-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.activity-item {
  display: flex;
  gap: 12px;
  align-items: flex-start;
}

.activity-dot {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  margin-top: 6px;
  flex-shrink: 0;
}

.activity-text {
  font-size: 14px;
  color: var(--text-primary);
}

.activity-time {
  font-size: 12px;
  color: var(--text-secondary);
}

@media (max-width: 900px) {
  .dashboard-grid {
    grid-template-columns: 1fr;
  }
}
</style>
