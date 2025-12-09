<template>
  <div class="user-management">
    <!-- 搜索和操作栏 -->
    <div class="toolbar">
      <div class="search-area">
        <el-input
          v-model="searchQuery"
          placeholder="搜索用户名/邮箱"
          prefix-icon="Search"
          clearable
          style="width: 300px"
          @input="handleSearch"
        />
        <el-select v-model="statusFilter" placeholder="用户状态" clearable style="width: 120px">
          <el-option label="全部" value="" />
          <el-option label="正常" value="active" />
          <el-option label="禁用" value="inactive" />
        </el-select>
        <el-select v-model="roleFilter" placeholder="用户角色" clearable style="width: 120px">
          <el-option label="全部" value="" />
          <el-option label="普通用户" value="user" />
          <el-option label="管理员" value="admin" />
        </el-select>
      </div>
      <div class="action-area">
        <el-button type="primary" @click="exportUsers">
          <el-icon><Download /></el-icon>
          导出数据
        </el-button>
      </div>
    </div>
    
    <!-- 用户表格 -->
    <div class="table-container">
      <el-table 
        :data="users" 
        v-loading="loading"
        stripe
        style="width: 100%"
      >
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column label="用户" min-width="200">
          <template #default="{ row }">
            <div class="user-cell">
              <el-avatar :size="40">
                {{ row.username?.[0]?.toUpperCase() }}
              </el-avatar>
              <div class="user-info">
                <div class="username">
                  {{ row.username }}
                  <el-tag v-if="row.is_admin" type="danger" size="small">管理员</el-tag>
                </div>
                <div class="email">{{ row.email }}</div>
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="nickname" label="昵称" width="120">
          <template #default="{ row }">
            {{ row.nickname || '-' }}
          </template>
        </el-table-column>
        <el-table-column prop="school" label="学校" width="150">
          <template #default="{ row }">
            {{ row.school || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="学习数据" width="150">
          <template #default="{ row }">
            <div class="study-stats">
              <span>🔥 {{ row.streak_days || 0 }}天</span>
              <span>📝 {{ row.note_count || 0 }}笔记</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="注册时间" width="170">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column prop="last_login" label="最后登录" width="170">
          <template #default="{ row }">
            {{ row.last_login ? formatDate(row.last_login) : '从未登录' }}
          </template>
        </el-table-column>
        <el-table-column label="状态" width="80" align="center">
          <template #default="{ row }">
            <el-tag :type="row.is_active ? 'success' : 'danger'" size="small">
              {{ row.is_active ? '正常' : '禁用' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button text type="primary" size="small" @click="viewUser(row)">
              查看
            </el-button>
            <el-button 
              text 
              :type="row.is_active ? 'warning' : 'success'" 
              size="small"
              @click="toggleUserStatus(row)"
            >
              {{ row.is_active ? '禁用' : '启用' }}
            </el-button>
            <el-button 
              text 
              :type="row.is_admin ? 'info' : 'danger'" 
              size="small"
              @click="toggleAdminRole(row)"
              :disabled="row.id === currentUserId"
            >
              {{ row.is_admin ? '取消管理员' : '设为管理员' }}
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 分页 -->
      <div class="pagination">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="fetchUsers"
          @current-change="fetchUsers"
        />
      </div>
    </div>
    
    <!-- 用户详情弹窗 -->
    <el-dialog v-model="showUserDialog" title="用户详情" width="600px">
      <div class="user-detail" v-if="selectedUser">
        <div class="detail-header">
          <el-avatar :size="80">
            {{ selectedUser.username?.[0]?.toUpperCase() }}
          </el-avatar>
          <div class="detail-info">
            <h3>{{ selectedUser.nickname || selectedUser.username }}</h3>
            <p>@{{ selectedUser.username }}</p>
            <div class="detail-tags">
              <el-tag v-if="selectedUser.is_admin" type="danger">管理员</el-tag>
              <el-tag :type="selectedUser.is_active ? 'success' : 'danger'">
                {{ selectedUser.is_active ? '正常' : '已禁用' }}
              </el-tag>
            </div>
          </div>
        </div>
        
        <el-descriptions :column="2" border class="detail-desc">
          <el-descriptions-item label="用户ID">{{ selectedUser.id }}</el-descriptions-item>
          <el-descriptions-item label="邮箱">{{ selectedUser.email }}</el-descriptions-item>
          <el-descriptions-item label="手机">{{ selectedUser.phone || '-' }}</el-descriptions-item>
          <el-descriptions-item label="性别">
            {{ { male: '男', female: '女', other: '保密' }[selectedUser.gender] || '-' }}
          </el-descriptions-item>
          <el-descriptions-item label="学校">{{ selectedUser.school || '-' }}</el-descriptions-item>
          <el-descriptions-item label="专业">{{ selectedUser.major || '-' }}</el-descriptions-item>
          <el-descriptions-item label="年级">{{ selectedUser.grade || '-' }}</el-descriptions-item>
          <el-descriptions-item label="学习目标">{{ selectedUser.study_goal || '-' }}</el-descriptions-item>
          <el-descriptions-item label="连续学习">{{ selectedUser.streak_days || 0 }} 天</el-descriptions-item>
          <el-descriptions-item label="学习时长">{{ selectedUser.total_study_time || 0 }} 分钟</el-descriptions-item>
          <el-descriptions-item label="注册时间" :span="2">{{ formatDate(selectedUser.created_at) }}</el-descriptions-item>
          <el-descriptions-item label="个人简介" :span="2">
            {{ selectedUser.bio || '暂无简介' }}
          </el-descriptions-item>
        </el-descriptions>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Download } from '@element-plus/icons-vue'
import { adminApi } from '@/api/admin'
import { useUserStore } from '@/store/user'

const userStore = useUserStore()
const currentUserId = computed(() => userStore.userInfo?.id)

const loading = ref(false)
const users = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)

const searchQuery = ref('')
const statusFilter = ref('')
const roleFilter = ref('')

const showUserDialog = ref(false)
const selectedUser = ref(null)

// 搜索防抖
let searchTimer = null
const handleSearch = () => {
  if (searchTimer) clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    currentPage.value = 1
    fetchUsers()
  }, 300)
}

// 获取用户列表
const fetchUsers = async () => {
  loading.value = true
  try {
    const data = await adminApi.getUsers({
      page: currentPage.value,
      pageSize: pageSize.value,
      search: searchQuery.value,
      status: statusFilter.value,
      role: roleFilter.value
    })
    users.value = data.users || []
    total.value = data.total || 0
  } catch (error) {
    console.error('获取用户列表失败:', error)
    ElMessage.error('获取用户列表失败')
  } finally {
    loading.value = false
  }
}

// 查看用户详情
const viewUser = (user) => {
  selectedUser.value = user
  showUserDialog.value = true
}

// 切换用户状态
const toggleUserStatus = async (user) => {
  const action = user.is_active ? '禁用' : '启用'
  try {
    await ElMessageBox.confirm(
      `确定要${action}用户 "${user.username}" 吗？`,
      '确认操作',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
    )
    
    await adminApi.updateUserStatus(user.id, !user.is_active)
    user.is_active = !user.is_active
    ElMessage.success(`已${action}用户`)
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

// 切换管理员角色
const toggleAdminRole = async (user) => {
  const action = user.is_admin ? '取消管理员权限' : '设置为管理员'
  try {
    await ElMessageBox.confirm(
      `确定要${action}用户 "${user.username}" 吗？`,
      '确认操作',
      { confirmButtonText: '确定', cancelButtonText: '取消', type: 'warning' }
    )
    
    await adminApi.updateUserRole(user.id, !user.is_admin)
    user.is_admin = !user.is_admin
    ElMessage.success('操作成功')
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

// 导出用户数据
const exportUsers = async () => {
  try {
    const loading = ElMessage({
      message: '正在导出用户数据...',
      type: 'info',
      duration: 0
    })
    
    // 构建查询参数
    const params = new URLSearchParams()
    if (searchQuery.value) params.append('search', searchQuery.value)
    if (statusFilter.value) params.append('status', statusFilter.value)
    if (roleFilter.value) params.append('role', roleFilter.value)
    
    const token = localStorage.getItem('token')
    const response = await fetch(`/api/admin/users/export?${params.toString()}`, {
      method: 'GET',
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    
    if (!response.ok) {
      const errorData = await response.json().catch(() => ({}))
      throw new Error(errorData.detail || '导出失败')
    }
    
    // 获取文件名
    const contentDisposition = response.headers.get('Content-Disposition')
    let filename = 'users_export.csv'
    if (contentDisposition) {
      const match = contentDisposition.match(/filename=(.+)/)
      if (match) filename = match[1]
    }
    
    // 下载文件
    const blob = await response.blob()
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = filename
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    window.URL.revokeObjectURL(url)
    
    loading.close()
    ElMessage.success('导出成功')
  } catch (error) {
    console.error('导出失败:', error)
    ElMessage.error(error.message || '导出失败，请重试')
  }
}

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleString('zh-CN')
}

onMounted(() => {
  fetchUsers()
})
</script>

<style scoped>
.user-management {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background: #fff;
  padding: 16px 20px;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.04);
}

.search-area {
  display: flex;
  gap: 12px;
}

.table-container {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.04);
}

.user-cell {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-info .username {
  font-weight: 500;
  display: flex;
  align-items: center;
  gap: 8px;
}

.user-info .email {
  font-size: 12px;
  color: #999;
}

.study-stats {
  display: flex;
  flex-direction: column;
  font-size: 12px;
  color: #666;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

/* 用户详情弹窗 */
.user-detail {
  padding: 10px;
}

.detail-header {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 24px;
  padding-bottom: 20px;
  border-bottom: 1px solid #eee;
}

.detail-info h3 {
  margin: 0 0 4px;
  font-size: 20px;
}

.detail-info p {
  margin: 0 0 8px;
  color: #999;
}

.detail-tags {
  display: flex;
  gap: 8px;
}

.detail-desc {
  margin-top: 16px;
}
</style>
