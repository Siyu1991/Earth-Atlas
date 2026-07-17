<template>
  <div class="admin-layout">
    <Sidebar />
    <div class="main-area">
      <TopBar />
      <main class="content">
        <router-view />
      </main>
    </div>
  </div>
</template>

<script setup>
import Sidebar from './Sidebar.vue'
import TopBar from './TopBar.vue'
import { useAuth } from '../composables/useAuth'

const { fetchUser } = useAuth()
fetchUser()
</script>

<style scoped>
.admin-layout {
  display: flex;
  min-height: 100vh;
}

.main-area {
  flex: 1;
  margin-left: 240px;
  display: flex;
  flex-direction: column;
}

.content {
  flex: 1;
  padding: 24px;
}

@media (max-width: 768px) {
  .main-area {
    margin-left: 0;
  }
}
</style>
