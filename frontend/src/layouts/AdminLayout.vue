<template>
  <div class="admin-layout">
    <!-- 侧边栏 -->
    <div class="admin-sidebar">
      <div class="admin-logo">
        <span class="logo-icon">⚙️</span>
        <span class="logo-text">管理后台</span>
      </div>
      
      <el-menu
        :default-active="activeMenu"
        router
        class="admin-menu"
        background-color="#1e1e2d"
        text-color="rgba(255,255,255,0.7)"
        active-text-color="#fff"
      >
        <el-menu-item index="/admin">
          <el-icon><DataAnalysis /></el-icon>
          <span>数据概览</span>
        </el-menu-item>
        
        <el-menu-item index="/admin/users">
          <el-icon><User /></el-icon>
          <span>用户管理</span>
        </el-menu-item>
        
        <el-sub-menu index="english">
          <template #title>
            <el-icon><Reading /></el-icon>
            <span>英语材料</span>
          </template>
          <el-menu-item index="/admin/words">
            <el-icon><Collection /></el-icon>
            <span>词库管理</span>
          </el-menu-item>
          <el-menu-item index="/admin/listening">
            <el-icon><Headset /></el-icon>
            <span>听力管理</span>
          </el-menu-item>
          <el-menu-item index="/admin/reading">
            <el-icon><Document /></el-icon>
            <span>阅读管理</span>
          </el-menu-item>
          <el-menu-item index="/admin/speaking">
            <el-icon><Microphone /></el-icon>
            <span>口语管理</span>
          </el-menu-item>
        </el-sub-menu>
        
        <el-menu-item index="/admin/programming">
          <el-icon><Monitor /></el-icon>
          <span>编程管理</span>
        </el-menu-item>
        
        <el-menu-item index="/admin/games">
          <el-icon><MagicStick /></el-icon>
          <span>游戏管理</span>
        </el-menu-item>
        
        <el-menu-item index="/admin/community">
          <el-icon><ChatDotRound /></el-icon>
          <span>社区管理</span>
        </el-menu-item>
        
        <el-menu-item index="/admin/notes">
          <el-icon><Notebook /></el-icon>
          <span>笔记管理</span>
        </el-menu-item>
        
        <el-menu-item index="/admin/settings">
          <el-icon><Setting /></el-icon>
          <span>系统设置</span>
        </el-menu-item>
      </el-menu>
      
      <div class="sidebar-footer">
        <el-button text @click="backToUser">
          <el-icon><Back /></el-icon>
          返回用户端
        </el-button>
      </div>
    </div>
    
    <!-- 主内容区 -->
    <div class="admin-main">
      <!-- 顶部栏 -->
      <div class="admin-header">
        <div class="header-title">
          <h2>{{ pageTitle }}</h2>
        </div>
        <div class="header-right">
          <el-dropdown trigger="click">
            <div class="admin-user">
              <el-avatar :size="36">
                {{ userStore.userInfo?.username?.[0]?.toUpperCase() || 'A' }}
              </el-avatar>
              <span>{{ userStore.userInfo?.username }}</span>
              <el-tag size="small" type="danger">管理员</el-tag>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="backToUser">
                  <el-icon><Back /></el-icon> 返回用户端
                </el-dropdown-item>
                <el-dropdown-item divided @click="handleLogout">
                  <el-icon><SwitchButton /></el-icon> 退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </div>
      
      <!-- 内容区 -->
      <div class="admin-content">
        <router-view />
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useUserStore } from '@/store/user'
import { ElMessageBox } from 'element-plus'
import { 
  DataAnalysis, User, Reading, Notebook, Setting, 
  Back, SwitchButton, Headset, Document, Microphone, Collection, Monitor, MagicStick
} from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const activeMenu = computed(() => route.path)

const pageTitle = computed(() => {
  const titles = {
    '/admin': '数据概览',
    '/admin/users': '用户管理',
    '/admin/words': '词库管理',
    '/admin/listening': '听力管理',
    '/admin/reading': '阅读管理',
    '/admin/speaking': '口语管理',
    '/admin/programming': '编程管理',
    '/admin/games': '游戏管理',
    '/admin/community': '社区管理',
    '/admin/notes': '笔记管理',
    '/admin/settings': '系统设置'
  }
  return titles[route.path] || '管理后台'
})

const backToUser = () => {
  router.push('/')
}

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

<style scoped>
.admin-layout {
  display: flex;
  height: 100vh;
  background: #f0f2f5;
}

.admin-sidebar {
  width: 220px;
  background: #1e1e2d;
  display: flex;
  flex-direction: column;
}

.admin-logo {
  height: 60px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  border-bottom: 1px solid rgba(255,255,255,0.1);
}

.logo-icon {
  font-size: 24px;
  margin-right: 8px;
}

.logo-text {
  font-size: 18px;
  font-weight: 600;
}

.admin-menu {
  flex: 1;
  border-right: none;
}

.admin-menu :deep(.el-menu-item) {
  margin: 4px 8px;
  border-radius: 8px;
}

.admin-menu :deep(.el-sub-menu__title) {
  margin: 4px 8px;
  border-radius: 8px;
}

.admin-menu :deep(.el-sub-menu__title:hover) {
  background: rgba(255,255,255,0.1);
}

.admin-menu :deep(.el-sub-menu .el-menu-item) {
  margin: 4px 8px 4px 16px;
  min-width: auto;
  padding-left: 40px !important;
}

.admin-menu :deep(.el-menu-item.is-active) {
  background: linear-gradient(90deg, #667eea 0%, #764ba2 100%) !important;
}

.admin-menu :deep(.el-menu-item:hover) {
  background: rgba(255,255,255,0.1);
}

.sidebar-footer {
  padding: 16px;
  border-top: 1px solid rgba(255,255,255,0.1);
}

.sidebar-footer .el-button {
  color: rgba(255,255,255,0.7);
  width: 100%;
  justify-content: flex-start;
}

.sidebar-footer .el-button:hover {
  color: #fff;
}

.admin-main {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.admin-header {
  height: 60px;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 24px;
  box-shadow: 0 1px 4px rgba(0,0,0,0.08);
}

.header-title h2 {
  margin: 0;
  font-size: 18px;
  color: #333;
}

.admin-user {
  display: flex;
  align-items: center;
  gap: 10px;
  cursor: pointer;
}

.admin-user span {
  color: #333;
}

.admin-content {
  flex: 1;
  padding: 24px;
  overflow-y: auto;
}
</style>
