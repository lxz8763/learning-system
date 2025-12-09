<template>
  <div class="main-layout">
    <Splitpanes class="default-theme layout-splitpanes" @resize="onSidebarResize">
      <!-- 侧边栏 -->
      <Pane :size="sidebarSize" :min-size="12" :max-size="25" class="sidebar-pane">
        <div class="sidebar">
          <div class="logo">
            <span class="logo-icon">📚</span>
            <span class="logo-text">智能学习</span>
          </div>
          
          <el-menu
            :default-active="activeMenu"
            router
            class="sidebar-menu"
          >
            <el-menu-item index="/">
              <el-icon><HomeFilled /></el-icon>
              <span>学习主页</span>
            </el-menu-item>
            
            <el-sub-menu index="english">
              <template #title>
                <el-icon><Reading /></el-icon>
                <span>英语学习</span>
              </template>
              <el-menu-item index="/words">单词学习</el-menu-item>
              <el-menu-item index="/review">今日复习</el-menu-item>
              <el-menu-item index="/listening">听力学习</el-menu-item>
              <el-menu-item index="/reading">阅读学习</el-menu-item>
              <el-menu-item index="/speaking">口语学习</el-menu-item>
            </el-sub-menu>
            
            <el-menu-item index="/notes">
              <el-icon><Notebook /></el-icon>
              <span>学习笔记</span>
            </el-menu-item>
            
            <el-menu-item index="/documents">
              <el-icon><FolderOpened /></el-icon>
              <span>资料助手</span>
            </el-menu-item>
            
            <el-menu-item index="/programming">
              <el-icon><Cpu /></el-icon>
              <span>编程学习</span>
            </el-menu-item>
            
            <el-menu-item index="/games">
              <el-icon><MagicStick /></el-icon>
              <span>学习间歇室</span>
            </el-menu-item>
            
            <el-menu-item index="/community">
              <el-icon><ChatDotRound /></el-icon>
              <span>学习社区</span>
            </el-menu-item>
            
            <el-menu-item index="/todo">
              <el-icon><List /></el-icon>
              <span>计划本</span>
            </el-menu-item>
            
            <el-menu-item index="/stats">
              <el-icon><DataAnalysis /></el-icon>
              <span>学习统计</span>
            </el-menu-item>
            
            <el-menu-item index="/ai-advisor">
              <el-icon><Operation /></el-icon>
              <span>AI学习顾问</span>
            </el-menu-item>
          </el-menu>
        </div>
      </Pane>
      
      <!-- 主内容区 -->
      <Pane :size="100 - sidebarSize" class="content-pane">
        <el-container class="content-container">
          <!-- 顶部导航 -->
          <el-header class="header">
            <div class="header-left">
              <span class="greeting">{{ greeting }}，{{ userStore.userInfo?.nickname || userStore.userInfo?.username || '同学' }}！</span>
            </div>
            
            <div class="header-right">
              <!-- 通知 -->
              <NotificationPanel />
              
              <el-badge :value="streakDays" class="streak-badge" type="warning">
                <el-button text>
                  <el-icon><Trophy /></el-icon>
                  连续打卡
                </el-button>
              </el-badge>
              
              <el-dropdown trigger="click">
                <div class="user-info">
                  <el-avatar :size="32">
                    {{ (userStore.userInfo?.username || 'U')[0].toUpperCase() }}
                  </el-avatar>
                  <span class="username">{{ userStore.userInfo?.username }}</span>
                  <el-icon><ArrowDown /></el-icon>
                </div>
                <template #dropdown>
                  <el-dropdown-menu>
                    <el-dropdown-item @click="router.push('/profile')">
                      <el-icon><User /></el-icon> 个人中心
                    </el-dropdown-item>
                    <el-dropdown-item v-if="userStore.userInfo?.is_admin" @click="router.push('/admin')">
                      <el-icon><Setting /></el-icon> 管理后台
                    </el-dropdown-item>
                    <el-dropdown-item divided @click="handleLogout">
                      <el-icon><SwitchButton /></el-icon> 退出登录
                    </el-dropdown-item>
                  </el-dropdown-menu>
                </template>
              </el-dropdown>
            </div>
          </el-header>
          
          <!-- 内容区 -->
          <el-main class="main-content">
            <router-view />
          </el-main>
        </el-container>
      </Pane>
    </Splitpanes>

    <!-- 音效设置 -->
    <SoundSettings />

    <!-- 成就解锁动画容器 -->
    <div id="achievement-container"></div>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/store/user'
import { ElMessageBox } from 'element-plus'
import { Splitpanes, Pane } from 'splitpanes'
import 'splitpanes/dist/splitpanes.css'
import SoundSettings from '@/components/SoundSettings.vue'
import NotificationPanel from '@/components/NotificationPanel.vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

// 侧边栏宽度（百分比）
const sidebarSize = ref(15)

// 侧边栏大小调整
const onSidebarResize = (panes) => {
  if (panes && panes.length > 0) {
    sidebarSize.value = panes[0].size
  }
}

const activeMenu = computed(() => route.path)
const streakDays = computed(() => userStore.userInfo?.streak_days || 0)

const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour < 6) return '夜深了'
  if (hour < 9) return '早上好'
  if (hour < 12) return '上午好'
  if (hour < 14) return '中午好'
  if (hour < 18) return '下午好'
  if (hour < 22) return '晚上好'
  return '夜深了'
})

const handleLogout = async () => {
  await ElMessageBox.confirm('确定要退出登录吗？', '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  })
  
  userStore.logout()
  router.push('/login')
}
</script>

<style lang="scss" scoped>
.main-layout {
  height: 100vh;
  width: 100vw;
  overflow: hidden;
}

/* Splitpanes 主题定制 */
.layout-splitpanes {
  height: 100%;
}

:deep(.splitpanes.default-theme) {
  background: #f5f7fa;
}

:deep(.splitpanes.default-theme .splitpanes__pane) {
  background: transparent;
}

:deep(.splitpanes.default-theme .splitpanes__splitter) {
  background-color: #1a252f;
  width: 4px;
  border: none;
  position: relative;
  z-index: 10;
}

:deep(.splitpanes.default-theme .splitpanes__splitter:hover) {
  background-color: #667eea;
}

:deep(.splitpanes.default-theme .splitpanes__splitter:before) {
  content: '';
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  width: 2px;
  height: 40px;
  border-radius: 1px;
  background-color: rgba(255, 255, 255, 0.3);
}

:deep(.splitpanes.default-theme .splitpanes__splitter:hover:before) {
  background-color: rgba(255, 255, 255, 0.8);
}

.sidebar-pane {
  min-width: 180px;
}

.content-pane {
  display: flex;
  flex-direction: column;
}

.content-container {
  height: 100%;
  flex-direction: column;
}

.sidebar {
  height: 100%;
  background: linear-gradient(180deg, #2c3e50 0%, #1a252f 100%);
  overflow-y: auto;
  
  .logo {
    height: 60px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: #fff;
    
    .logo-icon {
      font-size: 28px;
      margin-right: 8px;
    }
    
    .logo-text {
      font-size: 18px;
      font-weight: 600;
      white-space: nowrap;
    }
  }
  
  .sidebar-menu {
    border-right: none;
    background: transparent;
    
    :deep(.el-menu-item),
    :deep(.el-sub-menu__title) {
      color: rgba(255, 255, 255, 0.7);
      
      &:hover {
        background-color: rgba(255, 255, 255, 0.1);
        color: #fff;
      }
    }
    
    :deep(.el-menu-item.is-active) {
      background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
      color: #fff;
    }
    
    :deep(.el-sub-menu) {
      .el-menu {
        background: rgba(0, 0, 0, 0.2);
        
        .el-menu-item {
          padding-left: 50px !important;
          color: rgba(255, 255, 255, 0.65);
          
          &:hover {
            background-color: rgba(255, 255, 255, 0.1);
            color: #fff;
          }
          
          &.is-active {
            background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
            color: #fff;
          }
        }
      }
    }
    
    :deep(.el-sub-menu.is-opened > .el-sub-menu__title) {
      color: #fff;
    }
  }
}

.header {
  background: #fff;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  
  .header-left {
    .greeting {
      font-size: 16px;
      color: #333;
    }
  }
  
  .header-right {
    display: flex;
    align-items: center;
    gap: 20px;
    
    .user-info {
      display: flex;
      align-items: center;
      gap: 8px;
      cursor: pointer;
      
      .username {
        color: #333;
      }
    }
  }
}

.main-content {
  background: #f5f7fa;
  padding: 20px;
}
</style>
