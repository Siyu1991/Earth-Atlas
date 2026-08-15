<template>
  <div class="community-page">
    <div class="page-header">
      <h2>{{ t('community.heading') }}</h2>
      <div class="tab-bar">
        <button :class="['tab', activeTab === 'posts' && 'active']" @click="activeTab = 'posts'">{{ t('community.posts') }}</button>
        <button :class="['tab', activeTab === 'comments' && 'active']" @click="activeTab = 'comments'">{{ t('community.comments') }}</button>
      </div>
    </div>

    <div v-if="activeTab === 'posts'" class="moderation-list">
      <div v-for="post in posts" :key="post.id" class="mod-card card">
        <div class="mod-header">
          <div class="mod-user">
            <div class="avatar">{{ post.author?.[0] || 'U' }}</div>
            <div>
              <span class="mod-author">{{ post.author }}</span>
              <span class="mod-time">{{ post.created_at }}</span>
            </div>
          </div>
          <span :class="'badge badge-' + getPostStatusColor(post.status)">{{ statusLabel(post.status) }}</span>
        </div>
        <p class="mod-content">{{ post.content }}</p>
        <div class="mod-footer">
          <span class="mod-stats">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M14 9V5a3 3 0 0 0-3-3l-4 9v11h11.28a2 2 0 0 0 2-1.7l1.38-9a2 2 0 0 0-2-2.3H14z"/></svg>
            {{ post.likes || 0 }}
          </span>
          <span class="mod-stats">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>
            {{ post.comment_count || 0 }}
          </span>
          <div class="mod-actions" v-if="post.status === 'pending' || post.status === 'flagged'">
            <button class="btn btn-sm btn-primary" @click="moderatePost(post, 'approved')">{{ t('common.approve') }}</button>
            <button class="btn btn-sm btn-danger" @click="moderatePost(post, 'removed')">{{ t('common.remove') }}</button>
          </div>
          <div class="mod-actions" v-else>
            <button class="btn btn-sm btn-danger" @click="moderatePost(post, 'removed')">{{ t('common.remove') }}</button>
          </div>
        </div>
      </div>
    </div>

    <div v-if="activeTab === 'comments'" class="moderation-list">
      <div v-for="comment in comments" :key="comment.id" class="mod-card card">
        <div class="mod-header">
          <div class="mod-user">
            <div class="avatar">{{ comment.author?.[0] || 'U' }}</div>
            <div>
              <span class="mod-author">{{ comment.author }}</span>
              <span class="mod-time">{{ comment.created_at }}</span>
            </div>
          </div>
          <span :class="'badge badge-' + getCommentStatusColor(comment.status)">{{ statusLabel(comment.status) }}</span>
        </div>
        <p class="mod-content">{{ comment.content }}</p>
        <div class="mod-footer">
          <span class="mod-target">{{ t('community.on', { title: comment.target_title }) }}</span>
          <div class="mod-actions" v-if="comment.status === 'pending' || comment.status === 'flagged'">
            <button class="btn btn-sm btn-primary" @click="moderateComment(comment, 'approved')">{{ t('common.approve') }}</button>
            <button class="btn btn-sm btn-danger" @click="moderateComment(comment, 'removed')">{{ t('common.remove') }}</button>
          </div>
          <div class="mod-actions" v-else>
            <button class="btn btn-sm btn-danger" @click="moderateComment(comment, 'removed')">{{ t('common.remove') }}</button>
          </div>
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
const activeTab = ref('posts')
const posts = ref([])
const comments = ref([])

function getPostStatusColor(s) { return { approved: 'green', pending: 'yellow', flagged: 'red', removed: 'gray' }[s] || 'gray' }
function getCommentStatusColor(s) { return { approved: 'green', pending: 'yellow', flagged: 'red', removed: 'gray' }[s] || 'gray' }
function statusLabel(status) { return t(`common.status.${status}`) }

async function moderatePost(post, status) {
  try {
    await api.patch(`/community/posts/${post.id}/moderate`, { status })
    post.status = status
  } catch (e) { alert(t('common.error', { message: e.message })) }
}

async function moderateComment(comment, status) {
  try {
    await api.patch(`/community/comments/${comment.id}/moderate`, { status })
    comment.status = status
  } catch (e) { alert(t('common.error', { message: e.message })) }
}

onMounted(async () => {
  try {
    const [p, c] = await Promise.all([api.get('/community/posts?limit=50'), api.get('/community/comments?limit=50')])
    posts.value = p.items || p || []
    comments.value = c.items || c || []
  } catch {
    posts.value = [
      { id: 1, author: 'maria_naturalist', content: 'Amazing sighting of a leopard in the Serengeti today! The biodiversity here is incredible.', created_at: '2 hours ago', likes: 24, comment_count: 8, status: 'approved' },
      { id: 2, author: 'john_explorer', content: 'Has anyone else noticed the decline in amphibian populations in Central America?', created_at: '5 hours ago', likes: 18, comment_count: 12, status: 'pending' },
      { id: 3, author: 'suspicious_user', content: 'Buy cheap wildlife photography equipment at...', created_at: '1 hour ago', likes: 0, comment_count: 0, status: 'flagged' },
    ]
    comments.value = [
      { id: 1, author: 'anna_biologist', content: 'Great observation! The coloration suggests this is a juvenile.', created_at: '30 min ago', target_title: 'Leopard sighting #4521', status: 'approved' },
      { id: 2, author: 'peter_wildlife', content: 'I agree, the data from the past decade shows a clear downward trend.', created_at: '3 hours ago', target_title: 'Amphibian decline discussion', status: 'pending' },
      { id: 3, author: 'bot_account', content: 'Visit my website for free...', created_at: '45 min ago', target_title: 'Rainforest Explorer mission', status: 'flagged' },
    ]
  }
})
</script>

<style scoped>
.page-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
  flex-wrap: wrap;
  gap: 12px;
}

.page-header h2 {
  font-size: 20px;
  font-weight: 700;
}

.tab-bar {
  display: flex;
  gap: 4px;
  background: #f1f5f9;
  border-radius: 8px;
  padding: 4px;
}

.tab {
  padding: 6px 16px;
  border-radius: 6px;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
  background: transparent;
  transition: all 0.2s;
}

.tab.active {
  background: white;
  color: var(--text-primary);
  box-shadow: var(--shadow-sm);
}

.moderation-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.card {
  background: var(--card-bg);
  border-radius: var(--radius-lg);
  padding: 16px;
  box-shadow: var(--shadow-sm);
  border: 1px solid var(--border-color);
}

.mod-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 10px;
}

.mod-user {
  display: flex;
  align-items: center;
  gap: 10px;
}

.avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: var(--primary-bg);
  color: var(--primary);
  display: flex;
  align-items: center;
  justify-content: center;
  font-weight: 600;
  font-size: 14px;
}

.mod-author {
  font-weight: 600;
  font-size: 14px;
  display: block;
}

.mod-time {
  font-size: 12px;
  color: var(--text-secondary);
}

.mod-content {
  font-size: 14px;
  line-height: 1.6;
  margin-bottom: 12px;
}

.mod-footer {
  display: flex;
  align-items: center;
  gap: 16px;
}

.mod-stats {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 13px;
  color: var(--text-secondary);
}

.mod-target {
  font-size: 12px;
  color: var(--text-secondary);
  font-style: italic;
}

.mod-actions {
  margin-left: auto;
  display: flex;
  gap: 6px;
}
</style>
