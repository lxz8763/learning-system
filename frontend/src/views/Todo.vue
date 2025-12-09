<template>
  <div class="todo-page">
    <!-- 页面头部 -->
    <div class="page-header">
      <h2 class="page-title">📝 计划本</h2>
      <el-button type="primary" @click="openAddDialog">
        <el-icon><Plus /></el-icon> 添加任务
      </el-button>
    </div>

    <!-- 时间维度切换 -->
    <div class="time-tabs">
      <div 
        v-for="tab in timeTabs" 
        :key="tab.value"
        class="time-tab"
        :class="{ active: activeTab === tab.value }"
        @click="switchTab(tab.value)"
      >
        <span class="tab-icon">{{ tab.icon }}</span>
        <span class="tab-label">{{ tab.label }}</span>
        <el-badge 
          v-if="getTabCount(tab.value) > 0" 
          :value="getTabCount(tab.value)" 
          :type="tab.value === activeTab ? 'primary' : 'info'"
          class="tab-badge"
        />
      </div>
    </div>

    <!-- 统计概览 -->
    <div class="stats-overview">
      <div class="stat-item">
        <span class="stat-label">待完成</span>
        <span class="stat-value pending">{{ currentStats.pending }}</span>
      </div>
      <div class="stat-item">
        <span class="stat-label">已完成</span>
        <span class="stat-value completed">{{ currentStats.completed }}</span>
      </div>
      <div class="stat-item" v-if="stats.overdue > 0">
        <span class="stat-label">已过期</span>
        <span class="stat-value overdue">{{ stats.overdue }}</span>
      </div>
      <div class="stat-item" v-if="stats.upcoming_due > 0">
        <span class="stat-label">即将到期</span>
        <span class="stat-value upcoming">{{ stats.upcoming_due }}</span>
      </div>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <el-radio-group v-model="filterStatus" size="small">
        <el-radio-button value="all">全部</el-radio-button>
        <el-radio-button value="pending">待完成</el-radio-button>
        <el-radio-button value="completed">已完成</el-radio-button>
      </el-radio-group>
    </div>

    <!-- 待办列表 -->
    <div class="todo-list-container">
      <el-empty v-if="filteredTodos.length === 0" description="暂无待办事项" />
      
      <TransitionGroup name="todo" tag="div" class="todo-list">
        <div 
          v-for="todo in filteredTodos" 
          :key="todo.id" 
          class="todo-item"
          :class="{ 
            completed: todo.is_completed,
            ['priority-' + todo.priority]: true,
            overdue: isOverdue(todo),
            'due-soon': isDueSoon(todo)
          }"
        >
          <!-- 复选框 -->
          <el-checkbox
            :model-value="todo.is_completed"
            @change="(val) => handleToggle(todo, val)"
            size="large"
          />
          
          <!-- 内容区 -->
          <div class="todo-content">
            <span class="content-text">{{ todo.content }}</span>
            <div class="todo-meta">
              <el-tag 
                v-if="todo.priority > 0" 
                :type="priorityConfig[todo.priority].type"
                size="small"
              >
                {{ priorityConfig[todo.priority].label }}
              </el-tag>
              <!-- 截止日期和倒计时 -->
              <span v-if="todo.due_date" class="due-info" :class="getDueClass(todo)">
                <el-icon><Clock /></el-icon>
                {{ formatDueDate(todo.due_date) }}
                <span class="countdown" v-if="!todo.is_completed">
                  {{ getCountdown(todo.due_date) }}
                </span>
              </span>
            </div>
          </div>
          
          <!-- 操作按钮 -->
          <div class="todo-actions">
            <el-button text circle size="small" @click="editTodo(todo)">
              <el-icon><Edit /></el-icon>
            </el-button>
            <el-button text circle size="small" @click="handleDelete(todo.id)">
              <el-icon color="#f56c6c"><Delete /></el-icon>
            </el-button>
          </div>
        </div>
      </TransitionGroup>
    </div>

    <!-- 添加/编辑对话框 -->
    <el-dialog
      v-model="showAddDialog"
      :title="editingTodo ? '编辑任务' : '添加任务'"
      width="520px"
      @closed="resetForm"
    >
      <el-form :model="todoForm" label-position="top">
        <el-form-item label="任务内容" required>
          <el-input
            v-model="todoForm.content"
            type="textarea"
            :rows="3"
            placeholder="请输入任务内容..."
            maxlength="200"
            show-word-limit
          />
        </el-form-item>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="任务类型">
              <el-select v-model="todoForm.todo_type" style="width: 100%">
                <el-option 
                  v-for="tab in timeTabs" 
                  :key="tab.value" 
                  :label="tab.icon + ' ' + tab.label" 
                  :value="tab.value" 
                />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="优先级">
              <el-select v-model="todoForm.priority" style="width: 100%">
                <el-option :value="0" label="🔵 普通" />
                <el-option :value="1" label="🟡 重要" />
                <el-option :value="2" label="🔴 紧急" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item label="截止日期（可选）">
          <el-date-picker
            v-model="todoForm.due_date"
            type="date"
            placeholder="选择截止日期"
            format="YYYY年MM月DD日"
            value-format="YYYY-MM-DD"
            style="width: 100%"
            :disabled-date="disabledDate"
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit" :loading="submitting">
          {{ editingTodo ? '保存' : '添加' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Edit, Delete, Clock } from '@element-plus/icons-vue'
import { learningApi } from '@/api/learning'

// 时间维度配置
const timeTabs = [
  { value: 'daily', label: '今日计划', icon: '📅' },
  { value: 'weekly', label: '本周目标', icon: '📆' },
  { value: 'monthly', label: '本月规划', icon: '🗓️' },
  { value: 'yearly', label: '年度愿景', icon: '🎯' }
]

// 优先级配置
const priorityConfig = {
  0: { label: '普通', type: 'info' },
  1: { label: '重要', type: 'warning' },
  2: { label: '紧急', type: 'danger' }
}

// 状态
const todos = ref([])
const stats = reactive({
  daily: { total: 0, completed: 0, pending: 0 },
  weekly: { total: 0, completed: 0, pending: 0 },
  monthly: { total: 0, completed: 0, pending: 0 },
  yearly: { total: 0, completed: 0, pending: 0 },
  upcoming_due: 0,
  overdue: 0
})
const activeTab = ref('daily')
const filterStatus = ref('all')
const showAddDialog = ref(false)
const submitting = ref(false)
const editingTodo = ref(null)

const todoForm = reactive({
  content: '',
  priority: 0,
  todo_type: 'daily',
  due_date: null
})

// 倒计时刷新定时器
let countdownTimer = null

// 当前标签的统计
const currentStats = computed(() => {
  if (activeTab.value === 'all') {
    // 全部任务的统计汇总
    const allStats = ['daily', 'weekly', 'monthly', 'yearly'].reduce((acc, type) => {
      acc.total += stats[type]?.total || 0
      acc.completed += stats[type]?.completed || 0
      acc.pending += stats[type]?.pending || 0
      return acc
    }, { total: 0, completed: 0, pending: 0 })
    return allStats
  }
  return stats[activeTab.value] || { total: 0, completed: 0, pending: 0 }
})

// 获取标签数量
const getTabCount = (tabValue) => {
  if (tabValue === 'all') {
    return ['daily', 'weekly', 'monthly', 'yearly'].reduce((acc, type) => {
      return acc + (stats[type]?.pending || 0)
    }, 0)
  }
  return stats[tabValue]?.pending || 0
}

// 筛选后的待办列表
const filteredTodos = computed(() => {
  let result = todos.value
  
  if (filterStatus.value === 'pending') {
    result = result.filter(t => !t.is_completed)
  } else if (filterStatus.value === 'completed') {
    result = result.filter(t => t.is_completed)
  }
  
  return result
})

// 判断是否过期
const isOverdue = (todo) => {
  if (!todo.due_date || todo.is_completed) return false
  const dueDate = new Date(todo.due_date)
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  return dueDate < today
}

// 判断是否即将到期（3天内）
const isDueSoon = (todo) => {
  if (!todo.due_date || todo.is_completed || isOverdue(todo)) return false
  const dueDate = new Date(todo.due_date)
  const today = new Date()
  const diffDays = Math.ceil((dueDate - today) / (1000 * 60 * 60 * 24))
  return diffDays <= 3
}

// 格式化截止日期
const formatDueDate = (dateStr) => {
  const date = new Date(dateStr)
  const today = new Date()
  const tomorrow = new Date(today)
  tomorrow.setDate(tomorrow.getDate() + 1)
  
  if (date.toDateString() === today.toDateString()) {
    return '今天'
  } else if (date.toDateString() === tomorrow.toDateString()) {
    return '明天'
  } else {
    return `${date.getMonth() + 1}月${date.getDate()}日`
  }
}

// 获取倒计时文本
const getCountdown = (dateStr) => {
  const dueDate = new Date(dateStr)
  dueDate.setHours(23, 59, 59)
  const now = new Date()
  const diff = dueDate - now
  
  if (diff < 0) {
    const overdueDays = Math.ceil(Math.abs(diff) / (1000 * 60 * 60 * 24))
    return `已过期${overdueDays}天`
  }
  
  const days = Math.floor(diff / (1000 * 60 * 60 * 24))
  const hours = Math.floor((diff % (1000 * 60 * 60 * 24)) / (1000 * 60 * 60))
  
  if (days > 0) {
    return `剩余${days}天${hours}小时`
  } else if (hours > 0) {
    const minutes = Math.floor((diff % (1000 * 60 * 60)) / (1000 * 60))
    return `剩余${hours}小时${minutes}分`
  } else {
    const minutes = Math.floor(diff / (1000 * 60))
    return `剩余${minutes}分钟`
  }
}

// 获取截止日期样式类
const getDueClass = (todo) => {
  if (isOverdue(todo)) return 'overdue'
  if (isDueSoon(todo)) return 'due-soon'
  return ''
}

// 禁用过去的日期
const disabledDate = (date) => {
  const today = new Date()
  today.setHours(0, 0, 0, 0)
  return date < today
}

// 切换标签
const switchTab = async (tabValue) => {
  activeTab.value = tabValue
  await fetchTodos()
}

// 获取待办列表
const fetchTodos = async () => {
  try {
    if (activeTab.value === 'all') {
      // 获取全部任务
      todos.value = await learningApi.getTodos(null, null, true)
    } else {
      // 按类型获取
      todos.value = await learningApi.getTodos(activeTab.value)
    }
  } catch (error) {
    console.error('获取待办失败', error)
  }
}

// 获取统计
const fetchStats = async () => {
  try {
    const data = await learningApi.getTodoStats()
    Object.assign(stats, data)
  } catch (error) {
    console.error('获取统计失败', error)
  }
}

// 打开添加对话框
const openAddDialog = () => {
  todoForm.todo_type = activeTab.value
  showAddDialog.value = true
}

// 切换完成状态
const handleToggle = async (todo, completed) => {
  try {
    await learningApi.updateTodo(todo.id, { is_completed: completed })
    todo.is_completed = completed
    fetchStats()
    ElMessage.success(completed ? '🎉 任务完成！' : '已取消完成')
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

// 编辑待办
const editTodo = (todo) => {
  editingTodo.value = todo
  todoForm.content = todo.content
  todoForm.priority = todo.priority
  todoForm.todo_type = todo.todo_type
  todoForm.due_date = todo.due_date
  showAddDialog.value = true
}

// 删除待办
const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个任务吗？', '提示', {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await learningApi.deleteTodo(id)
    todos.value = todos.value.filter(t => t.id !== id)
    fetchStats()
    ElMessage.success('删除成功')
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 提交表单
const handleSubmit = async () => {
  if (!todoForm.content.trim()) {
    ElMessage.warning('请输入任务内容')
    return
  }
  
  submitting.value = true
  try {
    const submitData = {
      content: todoForm.content,
      priority: todoForm.priority,
      todo_type: todoForm.todo_type,
      due_date: todoForm.due_date || null
    }
    
    if (editingTodo.value) {
      await learningApi.updateTodo(editingTodo.value.id, submitData)
      Object.assign(editingTodo.value, submitData)
      ElMessage.success('保存成功')
    } else {
      const newTodo = await learningApi.createTodo(submitData)
      // 如果添加的任务类型与当前标签一致，添加到列表
      if (submitData.todo_type === activeTab.value) {
        todos.value.unshift(newTodo)
      }
      ElMessage.success('添加成功')
    }
    showAddDialog.value = false
    fetchStats()
  } catch (error) {
    ElMessage.error('操作失败')
  } finally {
    submitting.value = false
  }
}

// 重置表单
const resetForm = () => {
  editingTodo.value = null
  todoForm.content = ''
  todoForm.priority = 0
  todoForm.todo_type = activeTab.value
  todoForm.due_date = null
}

onMounted(() => {
  fetchTodos()
  fetchStats()
  // 每分钟刷新倒计时
  countdownTimer = setInterval(() => {
    // 触发响应式更新
    todos.value = [...todos.value]
  }, 60000)
})

onUnmounted(() => {
  if (countdownTimer) {
    clearInterval(countdownTimer)
  }
})
</script>

<style lang="scss" scoped>
.todo-page {
  padding: 20px;
  max-width: 900px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  
  .page-title {
    margin: 0;
    font-size: 24px;
  }
}

// 时间维度标签
.time-tabs {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
  background: #fff;
  padding: 16px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  
  .time-tab {
    flex: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    padding: 16px 12px;
    border-radius: 10px;
    cursor: pointer;
    transition: all 0.3s;
    position: relative;
    background: #f5f7fa;
    
    &:hover {
      background: #e8f4ff;
    }
    
    &.active {
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      color: #fff;
      
      .tab-label {
        color: #fff;
      }
    }
    
    .tab-icon {
      font-size: 28px;
      margin-bottom: 8px;
    }
    
    .tab-label {
      font-size: 14px;
      font-weight: 500;
      color: #666;
    }
    
    .tab-badge {
      position: absolute;
      top: 8px;
      right: 8px;
    }
  }
}

// 统计概览
.stats-overview {
  display: flex;
  gap: 20px;
  margin-bottom: 16px;
  padding: 16px 20px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  
  .stat-item {
    display: flex;
    align-items: center;
    gap: 8px;
    
    .stat-label {
      font-size: 14px;
      color: #666;
    }
    
    .stat-value {
      font-size: 20px;
      font-weight: 700;
      
      &.pending { color: #409eff; }
      &.completed { color: #67c23a; }
      &.overdue { color: #f56c6c; }
      &.upcoming { color: #e6a23c; }
    }
  }
}

.filter-bar {
  margin-bottom: 16px;
}

.todo-list-container {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
  min-height: 300px;
}

.todo-list {
  .todo-item {
    display: flex;
    align-items: center;
    padding: 16px;
    border-radius: 10px;
    margin-bottom: 12px;
    background: #f9fafb;
    border-left: 4px solid #e5e7eb;
    transition: all 0.3s;
    
    &:hover {
      background: #f3f4f6;
      
      .todo-actions {
        opacity: 1;
      }
    }
    
    &.completed {
      background: #f0fdf4;
      border-left-color: #22c55e;
      
      .content-text {
        text-decoration: line-through;
        color: #9ca3af;
      }
    }
    
    &.priority-1 {
      border-left-color: #f59e0b;
    }
    
    &.priority-2 {
      border-left-color: #ef4444;
    }
    
    &.overdue:not(.completed) {
      background: #fef2f2;
      border-left-color: #ef4444;
    }
    
    &.due-soon:not(.completed) {
      background: #fffbeb;
      border-left-color: #f59e0b;
    }
    
    .todo-content {
      flex: 1;
      margin-left: 12px;
      
      .content-text {
        font-size: 15px;
        color: #333;
        display: block;
        margin-bottom: 8px;
      }
      
      .todo-meta {
        display: flex;
        align-items: center;
        gap: 10px;
        flex-wrap: wrap;
        
        .due-info {
          display: flex;
          align-items: center;
          gap: 4px;
          font-size: 12px;
          color: #6b7280;
          padding: 2px 8px;
          background: #f3f4f6;
          border-radius: 4px;
          
          &.overdue {
            color: #ef4444;
            background: #fee2e2;
          }
          
          &.due-soon {
            color: #d97706;
            background: #fef3c7;
          }
          
          .countdown {
            margin-left: 6px;
            font-weight: 500;
          }
        }
      }
    }
    
    .todo-actions {
      opacity: 0;
      transition: opacity 0.2s;
      display: flex;
      gap: 4px;
    }
  }
}

// 动画
.todo-enter-active,
.todo-leave-active {
  transition: all 0.3s ease;
}

.todo-enter-from {
  opacity: 0;
  transform: translateY(-10px);
}

.todo-leave-to {
  opacity: 0;
  transform: translateX(20px);
}
</style>
