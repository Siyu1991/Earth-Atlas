<template>
  <div class="settings-page">
    <h2>{{ t('settings.heading') }}</h2>

    <div class="settings-grid">
      <div class="card settings-section">
        <h3>{{ t('settings.general') }}</h3>
        <div class="form-group">
          <label>{{ t('settings.platformName') }}</label>
          <input v-model="settings.platform_name" class="form-input" />
        </div>
        <div class="form-group">
          <label>{{ t('settings.description') }}</label>
          <textarea v-model="settings.description" class="form-input" rows="3"></textarea>
        </div>
        <div class="form-group">
          <label>{{ t('settings.maintenance') }}</label>
          <div class="toggle-row">
            <label class="toggle">
              <input type="checkbox" v-model="settings.maintenance_mode" />
              <span class="toggle-slider"></span>
            </label>
            <span class="toggle-label">{{ settings.maintenance_mode ? t('common.enabled') : t('common.disabled') }}</span>
          </div>
        </div>
        <button class="btn btn-primary" @click="saveGeneral">{{ t('settings.save') }}</button>
      </div>

      <div class="card settings-section">
        <h3>{{ t('settings.ai') }}</h3>
        <div class="form-group">
          <label>{{ t('settings.provider') }}</label>
          <select v-model="settings.ai_provider" class="form-input">
            <option value="openai">OpenAI</option>
            <option value="anthropic">Anthropic</option>
            <option value="google">Google AI</option>
          </select>
        </div>
        <div class="form-group">
          <label>{{ t('settings.apiKey') }}</label>
          <input v-model="settings.ai_api_key" type="password" class="form-input" placeholder="sk-..." />
        </div>
        <div class="form-group">
          <label>{{ t('settings.model') }}</label>
          <input v-model="settings.ai_model" class="form-input" placeholder="gpt-4o" />
        </div>
        <div class="form-group">
          <label>{{ t('settings.maxTokens') }}</label>
          <input v-model.number="settings.ai_max_tokens" type="number" class="form-input" />
        </div>
        <button class="btn btn-primary" @click="saveAI">{{ t('settings.saveAi') }}</button>
      </div>

      <div class="card settings-section">
        <h3>{{ t('settings.email') }}</h3>
        <div class="form-group">
          <label>{{ t('settings.smtpHost') }}</label>
          <input v-model="settings.smtp_host" class="form-input" />
        </div>
        <div class="form-group">
          <label>{{ t('settings.smtpPort') }}</label>
          <input v-model="settings.smtp_port" class="form-input" />
        </div>
        <div class="form-group">
          <label>{{ t('settings.fromEmail') }}</label>
          <input v-model="settings.smtp_from" class="form-input" />
        </div>
        <button class="btn btn-primary" @click="saveEmail">{{ t('settings.saveEmail') }}</button>
      </div>

      <div class="card settings-section">
        <h3>{{ t('settings.storage') }}</h3>
        <div class="storage-info">
          <div class="storage-row">
            <span>{{ t('settings.images') }}</span>
            <span>2.4 GB</span>
          </div>
          <div class="storage-row">
            <span>{{ t('settings.documents') }}</span>
            <span>156 MB</span>
          </div>
          <div class="storage-row">
            <span>{{ t('settings.database') }}</span>
            <span>890 MB</span>
          </div>
          <div class="storage-bar">
            <div class="storage-fill" style="width: 34%"></div>
          </div>
          <span class="storage-text">{{ t('settings.storageUsed') }}</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import api from '../api'
import { useLocale } from '../composables/useLocale'

const { t } = useLocale()
const settings = ref({
  platform_name: 'Earth Atlas',
  description: 'A biodiversity platform for documenting and discovering species around the world.',
  maintenance_mode: false,
  ai_provider: 'openai',
  ai_api_key: '',
  ai_model: 'gpt-4o',
  ai_max_tokens: 4096,
  smtp_host: '',
  smtp_port: '587',
  smtp_from: '',
})

async function saveGeneral() {
  try {
    await api.put('/settings/general', {
      platform_name: settings.value.platform_name,
      description: settings.value.description,
      maintenance_mode: settings.value.maintenance_mode,
    })
    alert(t('settings.saved'))
  } catch (e) {
    alert(t('common.error', { message: e.message }))
  }
}

async function saveAI() {
  try {
    await api.put('/settings/ai', {
      provider: settings.value.ai_provider,
      api_key: settings.value.ai_api_key,
      model: settings.value.ai_model,
      max_tokens: settings.value.ai_max_tokens,
    })
    alert(t('settings.aiSaved'))
  } catch (e) {
    alert(t('common.error', { message: e.message }))
  }
}

async function saveEmail() {
  try {
    await api.put('/settings/email', {
      smtp_host: settings.value.smtp_host,
      smtp_port: settings.value.smtp_port,
      smtp_from: settings.value.smtp_from,
    })
    alert(t('settings.emailSaved'))
  } catch (e) {
    alert(t('common.error', { message: e.message }))
  }
}

onMounted(async () => {
  try {
    const data = await api.get('/settings')
    if (data) Object.assign(settings.value, data)
  } catch {
    // Use defaults
  }
})
</script>

<style scoped>
.settings-page h2 {
  font-size: 20px;
  font-weight: 700;
  margin-bottom: 20px;
}

.settings-grid {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(380px, 1fr));
  gap: 20px;
}

.card {
  background: var(--card-bg);
  border-radius: var(--radius-lg);
  padding: 24px;
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--border-color);
}

.card h3 {
  font-size: 16px;
  font-weight: 600;
  margin-bottom: 20px;
  padding-bottom: 12px;
  border-bottom: 1px solid var(--border-color);
}

.toggle-row {
  display: flex;
  align-items: center;
  gap: 12px;
}

.toggle {
  position: relative;
  width: 44px;
  height: 24px;
  cursor: pointer;
}

.toggle input {
  opacity: 0;
  width: 0;
  height: 0;
}

.toggle-slider {
  position: absolute;
  inset: 0;
  background: #cbd5e0;
  border-radius: 12px;
  transition: 0.3s;
}

.toggle-slider::before {
  content: '';
  position: absolute;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  background: white;
  top: 3px;
  left: 3px;
  transition: 0.3s;
}

.toggle input:checked + .toggle-slider {
  background: var(--primary);
}

.toggle input:checked + .toggle-slider::before {
  transform: translateX(20px);
}

.toggle-label {
  font-size: 14px;
  color: var(--text-secondary);
}

.storage-info {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.storage-row {
  display: flex;
  justify-content: space-between;
  font-size: 14px;
  color: var(--text-secondary);
}

.storage-bar {
  height: 8px;
  background: #e2e8f0;
  border-radius: 4px;
  overflow: hidden;
}

.storage-fill {
  height: 100%;
  background: linear-gradient(90deg, var(--primary), var(--primary-light));
  border-radius: 4px;
}

.storage-text {
  font-size: 12px;
  color: var(--text-secondary);
}
</style>
