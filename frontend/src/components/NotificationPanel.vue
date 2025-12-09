<template>
  <el-popover placement="bottom" :width="400" trigger="click">
    <template #reference>
      <el-badge :value="unreadCount" :hidden="unreadCount === 0" class="notification-badge">
        <el-button :icon="Bell" circle />
      </el-badge>
    </template>

    <div class="notification-panel">
      <div class="panel-header">
        <h3>通知</h3>
        <el-button 
          v-if="unreadCount > 0" 
          text 
          size="small" 
          @click="handleMarkAllRead"
        >
          全部已读
        </el-button>
      </div>

      <el-tabs v-model="activeTab" @tab-change="loadNotifications">
        <el-tab-pane label="全部" name="all"></el-tab-pane>
        <el-tab-pane label="未读" name="unread"></el-tab-pane>
      </el-tabs>

      <div class="notifications-list" v-loading="loading">
        <div v-if="notifications.length === 0" class="empty">
          <el-empty description="暂无通知" :image-size="60" />
        </div>

        <div
          v-for="noti in notifications"
          :key="noti.id"
          class="notification-item"
          :class="{ unread: !noti.is_read }"
          @click="handleNotificationClick(noti)"
        >
          <el-avatar 
            v-if="noti.related_user" 
            :src="getUserAvatar(noti.related_user.avatar)" 
            :size="40" 
          />
          <div class="noti-content">
            <p class="noti-text">{{ noti.content }}</p>
            <span class="noti-time">{{ formatTime(noti.created_at) }}</span>
          </div>
          <span v-if="!noti.is_read" class="unread-dot"></span>
        </div>
      </div>

      <div class="panel-footer" v-if="total > notifications.length">
        <el-button text @click="loadMore">查看更多</el-button>
      </div>
    </div>
  </el-popover>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Bell } from '@element-plus/icons-vue'
import { getNotifications, markNotificationRead, markAllRead } from '@/api/community'

const router = useRouter()

const loading = ref(false)
const activeTab = ref('all')
const notifications = ref([])
const unreadCount = ref(0)
const total = ref(0)
const page = ref(1)
const pageSize = 10

const loadNotifications = async (resetPage = true) => {
  if (resetPage) {
    page.value = 1
    notifications.value = []
  }

  loading.value = true
  try {
    const params = {
      page: page.value,
      page_size: pageSize,
      unread_only: activeTab.value === 'unread'
    }
    
    const response = await getNotifications(params)
    if (resetPage) {
      notifications.value = response.notifications || []
    } else {
      notifications.value.push(...(response.notifications || []))
    }
    
    total.value = response.total || 0
    unreadCount.value = response.unread_count || 0
  } catch (error) {
    console.error('加载通知失败', error)
  } finally {
    loading.value = false
  }
}

const loadMore = () => {
  page.value++
  loadNotifications(false)
}

const handleNotificationClick = async (noti) => {
  // 标记为已读
  if (!noti.is_read) {
    try {
      await markNotificationRead(noti.id)
      noti.is_read = true
      unreadCount.value = Math.max(0, unreadCount.value - 1)
    } catch (error) {
      console.error('标记已读失败', error)
    }
  }

  // 跳转到相关页面
  if (noti.post_id) {
    router.push(`/community/${noti.post_id}`)
  } else if (noti.related_user) {
    router.push(`/community/user/${noti.related_user.id}`)
  }
}

const handleMarkAllRead = async () => {
  try {
    await markAllRead()
    notifications.value.forEach(n => n.is_read = true)
    unreadCount.value = 0
    ElMessage.success('已全部标记为已读')
  } catch (error) {
    console.error('操作失败', error)
    ElMessage.error('操作失败')
  }
}

const getUserAvatar = (avatar) => {
  if (!avatar) return ''
  return `http://localhost:8000${avatar}`
}

const formatTime = (time) => {
  if (!time) return ''
  
  const now = new Date()
  const notiTime = new Date(time)
  const diff = now - notiTime
  
  const minute = 60 * 1000
  const hour = 60 * minute
  const day = 24 * hour
  
  if (diff < minute) {
    return '刚刚'
  } else if (diff < hour) {
    return `${Math.floor(diff / minute)}分钟前`
  } else if (diff < day) {
    return `${Math.floor(diff / hour)}小时前`
  } else if (diff < 7 * day) {
    return `${Math.floor(diff / day)}天前`
  } else {
    return notiTime.toLocaleDateString('zh-CN')
  }
}

// 定时刷新通知
let refreshTimer = null
onMounted(() => {
  loadNotifications()
  
  // 每30秒刷新一次
  refreshTimer = setInterval(() => {
    loadNotifications(true)
  }, 30000)
})

// 组件卸载时清除定时器
import { onUnmounted } from 'vue'
onUnmounted(() => {
  if (refreshTimer) {
    clearInterval(refreshTimer)
  }
})
</script>

<style scoped lang="scss">
.notification-badge {
  :deep(.el-badge__content) {
    top: 8px;
    right: 12px;
  }
}

.notification-panel {
  .panel-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding-bottom: 15px;
    border-bottom: 1px solid #eee;

    h3 {
      margin: 0;
      font-size: 16px;
    }
  }

  .notifications-list {
    max-height: 400px;
    overflow-y: auto;

    .empty {
      padding: 20px 0;
    }

    .notification-item {
      display: flex;
      align-items: flex-start;
      gap: 12px;
      padding: 12px;
      cursor: pointer;
      transition: background 0.3s;
      border-radius: 4px;

      &:hover {
        background: #f5f7fa;
      }

      &.unread {
        background: #ecf5ff;

        &:hover {
          background: #d9ecff;
        }
      }

      .noti-content {
        flex: 1;

        .noti-text {
          margin: 0 0 5px;
          color: #303133;
          font-size: 14px;
          line-height: 1.5;
        }

        .noti-time {
          font-size: 12px;
          color: #909399;
        }
      }

      .unread-dot {
        width: 8px;
        height: 8px;
        background: #409eff;
        border-radius: 50%;
        margin-top: 8px;
        flex-shrink: 0;
      }
    }
  }

  .panel-footer {
    padding: 10px;
    text-align: center;
    border-top: 1px solid #eee;
  }
}
</style>
