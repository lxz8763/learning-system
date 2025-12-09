<template>
  <div class="listening-management">
    <!-- 统计卡片 -->
    <div class="stats-cards">
      <div class="stat-card">
        <div class="stat-icon primary">
          <el-icon><Headset /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.totalMaterials }}</div>
          <div class="stat-label">听力材料</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon success">
          <el-icon><VideoPlay /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.activeMaterials }}</div>
          <div class="stat-label">已启用</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon warning">
          <el-icon><Clock /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ formatDuration(stats.totalDuration) }}</div>
          <div class="stat-label">总时长</div>
        </div>
      </div>
    </div>

    <!-- 操作栏 -->
    <div class="action-bar">
      <div class="left">
        <el-input
          v-model="searchQuery"
          placeholder="搜索标题..."
          clearable
          style="width: 250px"
          @clear="fetchMaterials"
          @keyup.enter="fetchMaterials"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-select v-model="filterLevel" placeholder="难度" clearable style="width: 120px" @change="fetchMaterials">
          <el-option label="初级" value="beginner" />
          <el-option label="中级" value="intermediate" />
          <el-option label="高级" value="advanced" />
        </el-select>
        <el-select v-model="filterCategory" placeholder="分类" clearable style="width: 120px" @change="fetchMaterials">
          <el-option label="日常对话" value="daily" />
          <el-option label="新闻资讯" value="news" />
          <el-option label="学术讲座" value="academic" />
          <el-option label="商务英语" value="business" />
        </el-select>
      </div>
      <div class="right">
        <el-button type="primary" @click="openDialog('add')">
          <el-icon><Plus /></el-icon>
          添加材料
        </el-button>
      </div>
    </div>

    <!-- 材料列表 -->
    <el-table :data="materials" v-loading="loading" stripe>
      <el-table-column prop="id" label="ID" width="70" />
      <el-table-column prop="title" label="标题" min-width="200">
        <template #default="{ row }">
          <div class="title-cell">
            <el-icon class="title-icon"><Headset /></el-icon>
            <span>{{ row.title }}</span>
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="level" label="难度" width="100" align="center">
        <template #default="{ row }">
          <el-tag :type="getLevelType(row.level)" size="small">
            {{ getLevelText(row.level) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="category" label="分类" width="100" align="center">
        <template #default="{ row }">
          {{ getCategoryText(row.category) }}
        </template>
      </el-table-column>
      <el-table-column prop="duration" label="时长" width="80" align="center">
        <template #default="{ row }">
          {{ formatDuration(row.duration) }}
        </template>
      </el-table-column>
      <el-table-column prop="is_active" label="状态" width="80" align="center">
        <template #default="{ row }">
          <el-switch 
            v-model="row.is_active" 
            @change="toggleStatus(row)"
            size="small"
          />
        </template>
      </el-table-column>
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="{ row }">
          <el-button text type="primary" size="small" @click="openDialog('edit', row)">
            <el-icon><Edit /></el-icon>
            编辑
          </el-button>
          <el-button text type="danger" size="small" @click="deleteMaterial(row)">
            <el-icon><Delete /></el-icon>
            删除
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 分页 -->
    <div class="pagination-wrapper">
      <el-pagination
        v-model:current-page="pagination.page"
        v-model:page-size="pagination.pageSize"
        :total="pagination.total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next"
        @size-change="fetchMaterials"
        @current-change="fetchMaterials"
      />
    </div>

    <!-- 添加/编辑弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogMode === 'add' ? '添加听力材料' : '编辑听力材料'"
      width="700px"
      :close-on-click-modal="false"
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="标题" prop="title">
          <el-input v-model="form.title" placeholder="请输入标题" />
        </el-form-item>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="难度" prop="level">
              <el-select v-model="form.level" placeholder="选择难度" style="width: 100%">
                <el-option label="初级" value="beginner" />
                <el-option label="中级" value="intermediate" />
                <el-option label="高级" value="advanced" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="分类" prop="category">
              <el-select v-model="form.category" placeholder="选择分类" style="width: 100%">
                <el-option label="日常对话" value="daily" />
                <el-option label="新闻资讯" value="news" />
                <el-option label="学术讲座" value="academic" />
                <el-option label="商务英语" value="business" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="时长(秒)" prop="duration">
              <el-input-number v-model="form.duration" :min="1" :max="7200" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="状态">
              <el-switch v-model="form.is_active" active-text="启用" inactive-text="禁用" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="音频URL" prop="audio_url">
          <el-input v-model="form.audio_url" placeholder="请输入音频URL">
            <template #prepend>https://</template>
          </el-input>
        </el-form-item>

        <el-form-item label="原文内容" prop="transcript">
          <el-input 
            v-model="form.transcript" 
            type="textarea" 
            :rows="4"
            placeholder="请输入听力原文内容"
          />
        </el-form-item>

        <el-form-item label="中文翻译">
          <el-input 
            v-model="form.translation" 
            type="textarea" 
            :rows="3"
            placeholder="请输入中文翻译（可选）"
          />
        </el-form-item>

        <el-divider content-position="left">练习题（可选）</el-divider>

        <div class="questions-section">
          <div v-for="(q, index) in form.questions" :key="index" class="question-item">
            <div class="question-header">
              <span class="question-num">题目 {{ index + 1 }}</span>
              <el-button text type="danger" size="small" @click="removeQuestion(index)">
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
            <el-form-item label="题目">
              <el-input v-model="q.question" placeholder="请输入问题" />
            </el-form-item>
            <el-form-item label="选项">
              <div class="options-grid">
                <el-input v-model="q.options[0]" placeholder="选项A">
                  <template #prepend>A</template>
                </el-input>
                <el-input v-model="q.options[1]" placeholder="选项B">
                  <template #prepend>B</template>
                </el-input>
                <el-input v-model="q.options[2]" placeholder="选项C">
                  <template #prepend>C</template>
                </el-input>
                <el-input v-model="q.options[3]" placeholder="选项D">
                  <template #prepend>D</template>
                </el-input>
              </div>
            </el-form-item>
            <el-form-item label="正确答案">
              <el-select v-model="q.answer" placeholder="选择正确答案" style="width: 120px">
                <el-option label="A" :value="0" />
                <el-option label="B" :value="1" />
                <el-option label="C" :value="2" />
                <el-option label="D" :value="3" />
              </el-select>
            </el-form-item>
          </div>
          
          <el-button @click="addQuestion" style="width: 100%">
            <el-icon><Plus /></el-icon>
            添加题目
          </el-button>
        </div>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm" :loading="submitting">
          {{ dialogMode === 'add' ? '添加' : '保存' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Headset, VideoPlay, Clock, Search, Plus, Edit, Delete
} from '@element-plus/icons-vue'
import request from '@/api/request'

// 统计数据
const stats = ref({
  totalMaterials: 0,
  activeMaterials: 0,
  totalDuration: 0
})

// 列表数据
const materials = ref([])
const loading = ref(false)
const searchQuery = ref('')
const filterLevel = ref('')
const filterCategory = ref('')

// 分页
const pagination = reactive({
  page: 1,
  pageSize: 10,
  total: 0
})

// 弹窗
const dialogVisible = ref(false)
const dialogMode = ref('add')
const submitting = ref(false)
const formRef = ref(null)

// 表单数据
const getEmptyForm = () => ({
  title: '',
  level: 'intermediate',
  category: 'daily',
  duration: 60,
  audio_url: '',
  transcript: '',
  translation: '',
  is_active: true,
  questions: []
})

const form = ref(getEmptyForm())

// 表单验证规则
const rules = {
  title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
  level: [{ required: true, message: '请选择难度', trigger: 'change' }],
  category: [{ required: true, message: '请选择分类', trigger: 'change' }],
  duration: [{ required: true, message: '请输入时长', trigger: 'blur' }],
  transcript: [{ required: true, message: '请输入原文内容', trigger: 'blur' }]
}

// 获取列表数据
const fetchMaterials = async () => {
  loading.value = true
  try {
    const params = {
      skip: (pagination.page - 1) * pagination.pageSize,
      limit: pagination.pageSize
    }
    if (searchQuery.value) params.search = searchQuery.value
    if (filterLevel.value) params.level = filterLevel.value
    if (filterCategory.value) params.category = filterCategory.value
    
    const res = await request.get('/admin/english/listening', { params })
    materials.value = res.items || []
    pagination.total = res.total || 0
    
    // 更新统计
    stats.value = {
      totalMaterials: res.total || 0,
      activeMaterials: res.active_count || 0,
      totalDuration: res.total_duration || 0
    }
  } catch (error) {
    console.error('获取听力材料失败:', error)
    ElMessage.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

// 打开弹窗
const openDialog = (mode, row = null) => {
  dialogMode.value = mode
  if (mode === 'edit' && row) {
    form.value = {
      ...row,
      questions: row.questions || []
    }
  } else {
    form.value = getEmptyForm()
  }
  dialogVisible.value = true
}

// 提交表单
const submitForm = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    if (dialogMode.value === 'add') {
      await request.post('/admin/english/listening', form.value)
      ElMessage.success('添加成功')
    } else {
      await request.put(`/admin/english/listening/${form.value.id}`, form.value)
      ElMessage.success('更新成功')
    }
    dialogVisible.value = false
    fetchMaterials()
  } catch (error) {
    console.error('保存失败:', error)
    ElMessage.error(error.response?.data?.detail || '保存失败')
  } finally {
    submitting.value = false
  }
}

// 切换状态
const toggleStatus = async (row) => {
  try {
    await request.patch(`/admin/english/listening/${row.id}/status`, {
      is_active: row.is_active
    })
    ElMessage.success(row.is_active ? '已启用' : '已禁用')
  } catch (error) {
    row.is_active = !row.is_active
    ElMessage.error('操作失败')
  }
}

// 删除材料
const deleteMaterial = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要删除"${row.title}"吗？`, '删除确认', {
      type: 'warning'
    })
    await request.delete(`/admin/english/listening/${row.id}`)
    ElMessage.success('删除成功')
    fetchMaterials()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 添加/删除题目
const addQuestion = () => {
  form.value.questions.push({
    question: '',
    options: ['', '', '', ''],
    answer: 0
  })
}

const removeQuestion = (index) => {
  form.value.questions.splice(index, 1)
}

// 工具函数
const getLevelType = (level) => {
  const map = { beginner: 'success', intermediate: 'warning', advanced: 'danger' }
  return map[level] || 'info'
}

const getLevelText = (level) => {
  const map = { beginner: '初级', intermediate: '中级', advanced: '高级' }
  return map[level] || level
}

const getCategoryText = (category) => {
  const map = { daily: '日常对话', news: '新闻资讯', academic: '学术讲座', business: '商务英语' }
  return map[category] || category
}

const formatDuration = (seconds) => {
  if (!seconds) return '0:00'
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${mins}:${secs.toString().padStart(2, '0')}`
}

onMounted(() => {
  fetchMaterials()
})
</script>

<style scoped>
.listening-management {
  padding: 20px;
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.stat-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}

.stat-icon.primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.stat-icon.success {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  color: white;
}

.stat-icon.warning {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: white;
}

.stat-value {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 4px;
}

.action-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding: 16px 20px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

.action-bar .left {
  display: flex;
  gap: 12px;
}

.title-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.title-icon {
  color: #667eea;
}

.pagination-wrapper {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.questions-section {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 16px;
}

.question-item {
  background: #fff;
  border-radius: 8px;
  padding: 16px;
  margin-bottom: 16px;
  border: 1px solid #ebeef5;
}

.question-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.question-num {
  font-weight: 600;
  color: #667eea;
}

.options-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 12px;
}

:deep(.el-table) {
  border-radius: 12px;
  overflow: hidden;
}
</style>
