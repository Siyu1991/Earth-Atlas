<template>
  <div class="data-table-wrapper">
    <div class="table-toolbar" v-if="searchable">
      <div class="search-box">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><line x1="21" y1="21" x2="16.65" y2="16.65"/></svg>
        <input v-model="searchQuery" :placeholder="searchPlaceholder" class="search-input" />
      </div>
      <slot name="toolbar" />
    </div>

    <div class="table-container">
      <table class="data-table">
        <thead>
          <tr>
            <th v-for="col in columns" :key="col.key" @click="col.sortable !== false && toggleSort(col.key)" class="sortable">
              <div class="th-content">
                {{ col.label }}
                <span v-if="sortKey === col.key" class="sort-icon">
                  {{ sortOrder === 'asc' ? '↑' : '↓' }}
                </span>
              </div>
            </th>
          </tr>
        </thead>
        <tbody>
          <tr v-if="paginatedData.length === 0">
            <td :colspan="columns.length" class="empty-cell">
              <div class="empty-state">
                <p>{{ t('common.noData') }}</p>
              </div>
            </td>
          </tr>
          <tr v-for="(row, i) in paginatedData" :key="i" @click="$emit('row-click', row)" :class="{ clickable: true }">
            <td v-for="col in columns" :key="col.key">
              <slot :name="col.key" :row="row" :value="row[col.key]">
                {{ row[col.key] }}
              </slot>
            </td>
          </tr>
        </tbody>
      </table>
    </div>

    <div class="table-footer" v-if="totalPages > 1">
      <span class="page-info">
        {{ t('common.pageInfo', { from: (currentPage - 1) * perPage + 1, to: Math.min(currentPage * perPage, filteredData.length), total: filteredData.length }) }}
      </span>
      <div class="pagination">
        <button class="btn btn-sm btn-outline" :disabled="currentPage === 1" @click="currentPage--">{{ t('common.previous') }}</button>
        <span class="page-num">{{ currentPage }} / {{ totalPages }}</span>
        <button class="btn btn-sm btn-outline" :disabled="currentPage === totalPages" @click="currentPage++">{{ t('common.next') }}</button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useLocale } from '../composables/useLocale'

const { t } = useLocale()

const props = defineProps({
  columns: { type: Array, required: true },
  data: { type: Array, default: () => [] },
  perPage: { type: Number, default: 15 },
  searchPlaceholder: { type: String, default: 'Search...' },
  searchable: { type: Boolean, default: true },
})

defineEmits(['row-click'])

const searchQuery = ref('')
const sortKey = ref('')
const sortOrder = ref('asc')
const currentPage = ref(1)

function toggleSort(key) {
  if (sortKey.value === key) {
    sortOrder.value = sortOrder.value === 'asc' ? 'desc' : 'asc'
  } else {
    sortKey.value = key
    sortOrder.value = 'asc'
  }
}

const filteredData = computed(() => {
  let result = [...props.data]
  if (searchQuery.value) {
    const q = searchQuery.value.toLowerCase()
    result = result.filter(row =>
      Object.values(row).some(v => String(v).toLowerCase().includes(q))
    )
  }
  if (sortKey.value) {
    result.sort((a, b) => {
      const va = a[sortKey.value] ?? ''
      const vb = b[sortKey.value] ?? ''
      const cmp = String(va).localeCompare(String(vb))
      return sortOrder.value === 'asc' ? cmp : -cmp
    })
  }
  return result
})

const totalPages = computed(() => Math.ceil(filteredData.value.length / props.perPage))

const paginatedData = computed(() => {
  const start = (currentPage.value - 1) * props.perPage
  return filteredData.value.slice(start, start + props.perPage)
})
</script>

<style scoped>
.table-toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 16px;
  gap: 12px;
  flex-wrap: wrap;
}

.search-box {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-sm);
  background: white;
  min-width: 280px;
}

.search-input {
  border: none;
  outline: none;
  font-size: 14px;
  flex: 1;
  background: transparent;
}

.search-box svg {
  color: var(--text-secondary);
  flex-shrink: 0;
}

.table-container {
  overflow-x: auto;
  border: 1px solid var(--border-color);
  border-radius: var(--radius-md);
  background: white;
}

.data-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 14px;
}

.data-table th {
  padding: 12px 16px;
  text-align: left;
  font-weight: 600;
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 0.5px;
  color: var(--text-secondary);
  background: #f8fafc;
  border-bottom: 2px solid var(--border-color);
  white-space: nowrap;
}

.sortable {
  cursor: pointer;
  user-select: none;
}

.sortable:hover {
  color: var(--primary);
}

.th-content {
  display: flex;
  align-items: center;
  gap: 4px;
}

.sort-icon {
  font-size: 14px;
  color: var(--primary);
}

.data-table td {
  padding: 12px 16px;
  border-bottom: 1px solid var(--border-color);
  vertical-align: middle;
}

.clickable {
  cursor: pointer;
  transition: background 0.15s;
}

.clickable:hover {
  background: #f8fafc;
}

.table-footer {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 12px 0;
  font-size: 13px;
  color: var(--text-secondary);
}

.pagination {
  display: flex;
  align-items: center;
  gap: 12px;
}

.page-num {
  font-weight: 500;
  min-width: 60px;
  text-align: center;
}

.empty-cell {
  padding: 48px !important;
  text-align: center;
  color: var(--text-secondary);
}
</style>
