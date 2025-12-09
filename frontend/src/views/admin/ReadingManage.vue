<template>
  <div class="reading-management">
    <!-- 统计卡片 -->
    <div class="stats-cards">
      <div class="stat-card">
        <div class="stat-icon primary">
          <el-icon><Reading /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.totalArticles }}</div>
          <div class="stat-label">阅读材料</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon success">
          <el-icon><DocumentChecked /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.activeArticles }}</div>
          <div class="stat-label">已启用</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon warning">
          <el-icon><Edit /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.totalWords.toLocaleString() }}</div>
          <div class="stat-label">总字数</div>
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
          @clear="fetchArticles"
          @keyup.enter="fetchArticles"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-select v-model="filterLevel" placeholder="难度" clearable style="width: 120px" @change="fetchArticles">
          <el-option label="初级" value="beginner" />
          <el-option label="中级" value="intermediate" />
          <el-option label="高级" value="advanced" />
        </el-select>
        <el-select v-model="filterCategory" placeholder="分类" clearable style="width: 140px" @change="fetchArticles">
          <el-option label="科技" value="technology" />
          <el-option label="文化" value="culture" />
          <el-option label="商业" value="business" />
          <el-option label="科学" value="science" />
          <el-option label="生活" value="lifestyle" />
        </el-select>
      </div>
      <div class="right">
        <el-button type="primary" @click="openDialog('add')">
          <el-icon><Plus /></el-icon>
          添加文章
        </el-button>
      </div>
    </div>

    <!-- 文章列表 -->
    <el-table :data="articles" v-loading="loading" stripe>
      <el-table-column prop="id" label="ID" width="70" />
      <el-table-column prop="title" label="标题" min-width="200">
        <template #default="{ row }">
          <div class="title-cell">
            <el-icon class="title-icon"><Document /></el-icon>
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
      <el-table-column prop="word_count" label="字数" width="80" align="center">
        <template #default="{ row }">
          {{ row.word_count || '-' }}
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
      <el-table-column label="操作" width="200" fixed="right">
        <template #default="{ row }">
          <el-button text type="primary" size="small" @click="previewArticle(row)">
            <el-icon><View /></el-icon>
            预览
          </el-button>
          <el-button text type="primary" size="small" @click="openDialog('edit', row)">
            <el-icon><Edit /></el-icon>
            编辑
          </el-button>
          <el-button text type="danger" size="small" @click="deleteArticle(row)">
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
        @size-change="fetchArticles"
        @current-change="fetchArticles"
      />
    </div>

    <!-- 添加/编辑弹窗 -->
    <el-dialog
      v-model="dialogVisible"
      :title="dialogMode === 'add' ? '添加阅读文章' : '编辑阅读文章'"
      width="800px"
      :close-on-click-modal="false"
    >
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="标题" prop="title">
          <el-input v-model="form.title" placeholder="请输入文章标题" />
        </el-form-item>
        
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="难度" prop="level">
              <el-select v-model="form.level" placeholder="选择难度" style="width: 100%">
                <el-option label="初级" value="beginner" />
                <el-option label="中级" value="intermediate" />
                <el-option label="高级" value="advanced" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="分类" prop="category">
              <el-select v-model="form.category" placeholder="选择分类" style="width: 100%">
                <el-option label="科技" value="technology" />
                <el-option label="文化" value="culture" />
                <el-option label="商业" value="business" />
                <el-option label="科学" value="science" />
                <el-option label="生活" value="lifestyle" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="状态">
              <el-switch v-model="form.is_active" active-text="启用" inactive-text="禁用" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="文章内容" prop="content">
          <el-input 
            v-model="form.content" 
            type="textarea" 
            :rows="8"
            placeholder="请输入英文文章内容"
            @input="updateWordCount"
          />
          <div class="word-count">字数统计: {{ tempWordCount }} 词</div>
        </el-form-item>

        <el-form-item label="中文翻译">
          <el-input 
            v-model="form.translation" 
            type="textarea" 
            :rows="6"
            placeholder="请输入中文翻译（可选）"
          />
        </el-form-item>

        <el-divider content-position="left">阅读理解题（可选）</el-divider>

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
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="正确答案">
                  <el-select v-model="q.answer" placeholder="选择正确答案" style="width: 120px">
                    <el-option label="A" :value="0" />
                    <el-option label="B" :value="1" />
                    <el-option label="C" :value="2" />
                    <el-option label="D" :value="3" />
                  </el-select>
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="解析">
                  <el-input v-model="q.explanation" placeholder="答案解析（可选）" />
                </el-form-item>
              </el-col>
            </el-row>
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

    <!-- 预览弹窗 -->
    <el-dialog v-model="previewVisible" title="文章预览" width="700px">
      <div class="article-preview" v-if="previewData">
        <h2>{{ previewData.title }}</h2>
        <div class="meta">
          <el-tag :type="getLevelType(previewData.level)" size="small">
            {{ getLevelText(previewData.level) }}
          </el-tag>
          <span class="category">{{ getCategoryText(previewData.category) }}</span>
          <span class="word-count">{{ previewData.word_count }} 词</span>
        </div>
        <div class="content">{{ previewData.content }}</div>
        <div class="translation" v-if="previewData.translation">
          <h4>中文翻译</h4>
          <p>{{ previewData.translation }}</p>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Reading, DocumentChecked, Edit, Search, Plus, Delete, Document, View
} from '@element-plus/icons-vue'
import request from '@/api/request'

// 统计数据
const stats = ref({
  totalArticles: 0,
  activeArticles: 0,
  totalWords: 0
})

// 列表数据
const articles = ref([])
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
const tempWordCount = ref(0)

// 预览
const previewVisible = ref(false)
const previewData = ref(null)

// 表单数据
const getEmptyForm = () => ({
  title: '',
  level: 'intermediate',
  category: 'technology',
  content: '',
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
  content: [{ required: true, message: '请输入文章内容', trigger: 'blur' }]
}

// 获取列表数据
const fetchArticles = async () => {
  loading.value = true
  try {
    const params = {
      skip: (pagination.page - 1) * pagination.pageSize,
      limit: pagination.pageSize
    }
    if (searchQuery.value) params.search = searchQuery.value
    if (filterLevel.value) params.level = filterLevel.value
    if (filterCategory.value) params.category = filterCategory.value
    
    const res = await request.get('/admin/english/reading', { params })
    articles.value = res.items || []
    pagination.total = res.total || 0
    
    // 更新统计
    stats.value = {
      totalArticles: res.total || 0,
      activeArticles: res.active_count || 0,
      totalWords: res.total_words || 0
    }
  } catch (error) {
    console.error('获取阅读材料失败:', error)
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
    tempWordCount.value = row.word_count || 0
  } else {
    form.value = getEmptyForm()
    tempWordCount.value = 0
  }
  dialogVisible.value = true
}

// 更新字数统计
const updateWordCount = () => {
  const words = form.value.content.trim().split(/\s+/).filter(w => w.length > 0)
  tempWordCount.value = words.length
}

// 提交表单
const submitForm = async () => {
  const valid = await formRef.value?.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    // 计算字数
    const wordCount = form.value.content.trim().split(/\s+/).filter(w => w.length > 0).length
    const submitData = {
      ...form.value,
      word_count: wordCount
    }

    if (dialogMode.value === 'add') {
      await request.post('/admin/english/reading', submitData)
      ElMessage.success('添加成功')
    } else {
      await request.put(`/admin/english/reading/${form.value.id}`, submitData)
      ElMessage.success('更新成功')
    }
    dialogVisible.value = false
    fetchArticles()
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
    await request.patch(`/admin/english/reading/${row.id}/status`, {
      is_active: row.is_active
    })
    ElMessage.success(row.is_active ? '已启用' : '已禁用')
  } catch (error) {
    row.is_active = !row.is_active
    ElMessage.error('操作失败')
  }
}

// 删除文章
const deleteArticle = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要删除"${row.title}"吗？`, '删除确认', {
      type: 'warning'
    })
    await request.delete(`/admin/english/reading/${row.id}`)
    ElMessage.success('删除成功')
    fetchArticles()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 预览文章
const previewArticle = (row) => {
  previewData.value = row
  previewVisible.value = true
}

// 添加/删除题目
const addQuestion = () => {
  form.value.questions.push({
    question: '',
    options: ['', '', '', ''],
    answer: 0,
    explanation: ''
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
  const map = { 
    technology: '科技', 
    culture: '文化', 
    business: '商业', 
    science: '科学', 
    lifestyle: '生活' 
  }
  return map[category] || category
}

onMounted(() => {
  fetchArticles()
})
</script>

<style scoped>
.reading-management {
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
  background: linear-gradient(135deg, #f5af19 0%, #f12711 100%);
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

.word-count {
  margin-top: 8px;
  font-size: 13px;
  color: #909399;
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

.article-preview h2 {
  margin-bottom: 16px;
  color: #303133;
}

.article-preview .meta {
  display: flex;
  align-items: center;
  gap: 12px;
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid #ebeef5;
}

.article-preview .category {
  color: #606266;
}

.article-preview .content {
  line-height: 1.8;
  color: #303133;
  margin-bottom: 24px;
  white-space: pre-wrap;
}

.article-preview .translation {
  background: #f8f9fa;
  padding: 16px;
  border-radius: 8px;
}

.article-preview .translation h4 {
  margin-bottom: 12px;
  color: #606266;
}

.article-preview .translation p {
  line-height: 1.8;
  color: #606266;
}

:deep(.el-table) {
  border-radius: 12px;
  overflow: hidden;
}
</style>
