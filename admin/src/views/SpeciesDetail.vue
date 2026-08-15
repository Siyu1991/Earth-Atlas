<template>
  <div v-if="species" class="species-detail">
    <div class="detail-header">
      <div class="title-row">
        <button class="btn btn-outline" @click="$router.back()">{{ t('detail.back') }}</button>
        <div><h2>{{ species.common_name_zh || species.common_name }}</h2><p>{{ species.scientific_name }}</p></div>
      </div>
      <div class="header-actions">
        <span :class="['count-pill', { low: images.length < 30 }]">{{ t('detail.imageCount', { count: images.length }) }}</span>
        <button class="btn btn-primary" @click="editing = !editing">{{ editing ? t('detail.cancelEdit') : t('detail.edit') }}</button>
      </div>
    </div>

    <div v-if="message" :class="['notice', messageType]">{{ message }}</div>

    <form v-if="editing" class="card edit-card" @submit.prevent="saveSpecies">
      <h3>{{ t('detail.profile') }}</h3>
      <div class="form-grid">
        <div v-for="field in textFields" :key="field.key" class="form-group"><label>{{ t(field.labelKey) }}</label><input v-model="form[field.key]" class="form-input" /></div>
        <div class="form-group"><label>{{ t('detail.conservation') }}</label><select v-model="form.conservation_status" class="form-input"><option v-for="s in statuses" :key="s">{{ s }}</option></select></div>
        <div class="form-group"><label>{{ t('detail.featured') }}</label><select v-model="form.is_featured" class="form-input"><option :value="false">{{ t('detail.no') }}</option><option :value="true">{{ t('detail.yes') }}</option></select></div>
      </div>
      <div v-for="field in longFields" :key="field.key" class="form-group"><label>{{ t(field.labelKey) }}</label><textarea v-model="form[field.key]" rows="4" class="form-input"></textarea></div>
      <div class="form-actions"><button class="btn btn-primary" :disabled="saving">{{ saving ? t('common.saving') : t('detail.save') }}</button></div>
    </form>

    <div v-else class="summary-grid">
      <div class="card summary-card"><span>{{ t('detail.taxonomy') }}</span><strong>{{ species.kingdom }} / {{ species.class_name || '-' }} / {{ species.family || '-' }}</strong></div>
      <div class="card summary-card"><span>{{ t('detail.conservation') }}</span><strong>{{ species.conservation_status }}</strong></div>
      <div class="card summary-card"><span>{{ t('detail.localImages') }}</span><strong>{{ species.local_image_count }} / {{ species.image_count }}</strong></div>
      <div class="card summary-card"><span>{{ t('detail.observations') }}</span><strong>{{ species.observation_count || 0 }}</strong></div>
    </div>

    <div class="image-section">
      <div class="section-heading">
        <div><h3>{{ t('detail.imageReview') }}</h3><p>{{ t('detail.imageReviewHint') }}</p></div>
        <button class="btn btn-outline" @click="loadImages">{{ t('common.refresh') }}</button>
      </div>
      <div v-if="loadingImages" class="empty-state">{{ t('detail.loadingImages') }}</div>
      <div v-else class="image-grid">
        <article v-for="image in images" :key="image.stored_url" class="image-card">
          <div class="image-frame">
            <img :src="image.url" :alt="species.scientific_name" loading="lazy" />
            <span v-if="image.is_primary" class="primary-tag">{{ t('detail.primary') }}</span>
            <span :class="['tier-tag', image.source_tier || 'legacy']">{{ tierLabel(image.source_tier) }}</span>
          </div>
          <div class="image-info">
            <strong>{{ image.source || t('detail.legacyImage') }}</strong>
            <span>{{ image.license || t('detail.unknownLicense') }}</span>
            <span v-if="image.quality">{{ t('detail.score', { width: image.quality.width, height: image.quality.height, score: image.quality.score }) }}</span>
            <span v-if="image.creator">{{ image.creator }}</span>
          </div>
          <div class="image-actions">
            <a v-if="image.source_url" :href="image.source_url" target="_blank" rel="noopener" class="btn btn-sm btn-outline">{{ t('common.source') }}</a>
            <button v-if="!image.is_primary" class="btn btn-sm btn-outline" @click="setPrimary(image)">{{ t('detail.setPrimary') }}</button>
            <button class="btn btn-sm btn-danger" @click="rejectImage(image)">{{ t('common.delete') }}</button>
          </div>
        </article>
        <div v-if="!images.length" class="empty-state card">{{ t('detail.noImages') }}</div>
      </div>
    </div>
  </div>
  <div v-else class="empty-state">{{ loadError || t('detail.loading') }}</div>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useRoute } from 'vue-router'
import api from '../api'
import { useLocale } from '../composables/useLocale'

const { t } = useLocale()
const route = useRoute()
const species = ref(null)
const images = ref([])
const editing = ref(false)
const saving = ref(false)
const loadingImages = ref(false)
const loadError = ref('')
const message = ref('')
const messageType = ref('success')
const form = reactive({})
const statuses = ['DD', 'LC', 'NT', 'VU', 'EN', 'CR', 'EW', 'EX']
const textFields = [
  { key: 'scientific_name', labelKey: 'species.scientificName' }, { key: 'common_name', labelKey: 'species.englishName' },
  { key: 'common_name_zh', labelKey: 'species.chineseName' }, { key: 'kingdom', labelKey: 'species.kingdom' },
  { key: 'category', labelKey: 'field.category' }, { key: 'phylum', labelKey: 'field.phylum' },
  { key: 'class_name', labelKey: 'field.class' }, { key: 'order_name', labelKey: 'field.order' },
  { key: 'family', labelKey: 'field.family' }, { key: 'genus', labelKey: 'field.genus' },
]
const longFields = [
  { key: 'description', labelKey: 'species.description' }, { key: 'habitat', labelKey: 'field.habitat' },
  { key: 'geographic_range', labelKey: 'field.range' }, { key: 'behavior', labelKey: 'field.behavior' },
  { key: 'wikipedia_summary_zh', labelKey: 'field.wikipediaZh' },
]

function tierLabel(tier) { return t(`detail.tier.${['primary', 'fallback'].includes(tier) ? tier : 'legacy'}`) }
function notify(text, type = 'success') { message.value = text; messageType.value = type; window.setTimeout(() => { if (message.value === text) message.value = '' }, 5000) }

async function loadSpecies() {
  try { species.value = await api.get(`/admin/species/${route.params.id}`); Object.assign(form, species.value) }
  catch (e) { loadError.value = t('detail.loadSpeciesFailed', { message: e.message }) }
}

async function loadImages() {
  loadingImages.value = true
  try { const data = await api.get(`/admin/species/${route.params.id}/images`); images.value = data.items }
  catch (e) { notify(t('detail.loadImagesFailed', { message: e.message }), 'error') }
  finally { loadingImages.value = false }
}

async function saveSpecies() {
  saving.value = true
  const payload = {}
  for (const field of [...textFields, ...longFields]) payload[field.key] = form[field.key] || null
  payload.conservation_status = form.conservation_status
  payload.is_featured = Boolean(form.is_featured)
  try { species.value = await api.put(`/admin/species/${route.params.id}`, payload); editing.value = false; notify(t('detail.speciesSaved')) }
  catch (e) { notify(t('detail.saveFailed', { message: e.message }), 'error') }
  finally { saving.value = false }
}

async function setPrimary(image) {
  try { await api.post(`/admin/species/${route.params.id}/images/${image.index}/primary`, {}); await loadImages(); notify(t('detail.primaryUpdated')) }
  catch (e) { notify(t('detail.primaryFailed', { message: e.message }), 'error') }
}

async function rejectImage(image) {
  if (!window.confirm(t('detail.confirmDelete'))) return
  try {
    const result = await api.delete(`/admin/species/${route.params.id}/images/${image.index}`)
    await Promise.all([loadImages(), loadSpecies()])
    notify(result.recoverable_from ? t('detail.movedToTrash') : t('detail.remoteRemoved'))
  } catch (e) { notify(t('detail.deleteFailed', { message: e.message }), 'error') }
}

onMounted(async () => { await Promise.all([loadSpecies(), loadImages()]) })
</script>

<style scoped>
.detail-header,.title-row,.header-actions,.section-heading,.image-actions{display:flex;align-items:center}.detail-header,.section-heading{justify-content:space-between}.detail-header{margin-bottom:20px}.title-row{gap:14px}.title-row h2{font-size:24px}.title-row p{font-style:italic;color:var(--text-secondary)}.header-actions{gap:10px}.count-pill{padding:7px 12px;border-radius:20px;background:var(--primary-bg);color:var(--success);font-weight:700}.count-pill.low{background:var(--warning-light);color:var(--warning)}.notice{padding:10px 14px;border-radius:8px;margin-bottom:14px}.notice.success{background:var(--primary-bg);color:var(--success)}.notice.error{background:var(--danger-light);color:var(--danger)}.edit-card{padding:20px;margin-bottom:24px}.edit-card h3{margin-bottom:16px}.form-grid{display:grid;grid-template-columns:repeat(3,1fr);gap:0 14px}.form-actions{display:flex;justify-content:flex-end}.summary-grid{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin-bottom:26px}.summary-card{padding:16px}.summary-card span{display:block;font-size:12px;color:var(--text-secondary)}.summary-card strong{display:block;margin-top:4px}.section-heading{margin:20px 0 14px}.section-heading h3{font-size:20px}.section-heading p{font-size:13px;color:var(--text-secondary)}.image-grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}.image-card{background:white;border:1px solid var(--border-color);border-radius:12px;overflow:hidden}.image-frame{height:210px;background:#e8edf1;position:relative}.image-frame img{width:100%;height:100%;object-fit:cover}.primary-tag,.tier-tag{position:absolute;top:8px;padding:3px 8px;border-radius:12px;font-size:11px;font-weight:700}.primary-tag{left:8px;background:var(--primary);color:white}.tier-tag{right:8px;background:#fff;color:var(--text-secondary)}.tier-tag.primary{background:#e8f5e9;color:#2e7d32}.tier-tag.fallback{background:#fff3e0;color:#ef6c00}.image-info{padding:12px;min-height:92px}.image-info strong,.image-info span{display:block}.image-info strong{font-size:13px}.image-info span{font-size:11px;color:var(--text-secondary);margin-top:3px}.image-actions{gap:6px;padding:0 12px 12px}.image-actions .btn-danger{margin-left:auto}@media(max-width:1000px){.form-grid{grid-template-columns:1fr 1fr}.summary-grid{grid-template-columns:1fr 1fr}}@media(max-width:640px){.detail-header,.section-heading{align-items:flex-start;gap:12px;flex-direction:column}.form-grid,.summary-grid{grid-template-columns:1fr}}
</style>
