<template>
  <div class="words-management">
    <!-- 词库统计 -->
    <div class="stats-cards">
      <div class="stat-card">
        <div class="stat-icon books">
          <el-icon><Collection /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ wordStats.totalBooks }}</div>
          <div class="stat-label">词库数量</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon words">
          <el-icon><Reading /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ wordStats.totalWords.toLocaleString() }}</div>
          <div class="stat-label">单词总数</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon today">
          <el-icon><TrendCharts /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ wordStats.learnedToday }}</div>
          <div class="stat-label">今日学习</div>
        </div>
      </div>
    </div>
    
    <!-- 词库列表 -->
    <div class="wordbooks-section">
      <div class="section-header">
        <h3>词库列表</h3>
        <div class="header-actions">
          <el-button @click="downloadTemplate">
            <el-icon><Download /></el-icon>
            下载模板
          </el-button>
          <el-button type="primary" @click="showImportDialog = true">
            <el-icon><Upload /></el-icon>
            导入词库
          </el-button>
        </div>
      </div>
      
      <el-table :data="wordbooks" v-loading="loading" stripe>
        <el-table-column prop="book_id" label="词库ID" width="150" />
        <el-table-column prop="book_name" label="词库名称" min-width="200">
          <template #default="{ row }">
            <div class="book-name">
              <el-icon class="book-icon"><Notebook /></el-icon>
              <span>{{ row.book_name }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="word_count" label="单词数" width="100" align="center">
          <template #default="{ row }">
            <el-tag type="info">{{ row.word_count }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="user_count" label="学习人数" width="100" align="center">
          <template #default="{ row }">
            <span class="user-count">{{ row.user_count }} 人</span>
          </template>
        </el-table-column>
        <el-table-column label="标签" min-width="180">
          <template #default="{ row }">
            <el-tag 
              v-for="tag in parseTagString(row.tags)" 
              :key="tag" 
              size="small"
              class="tag-item"
            >
              {{ tag }}
            </el-tag>
            <span v-if="!row.tags" class="no-tag">-</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button text type="primary" size="small" @click="exportWordbook(row)">
              <el-icon><Download /></el-icon>
              导出
            </el-button>
            <el-button text type="danger" size="small" @click="deleteWordbook(row)">
              <el-icon><Delete /></el-icon>
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <div v-if="wordbooks.length === 0 && !loading" class="empty-tip">
        <el-empty description="暂无词库数据">
          <el-button type="primary" @click="showImportDialog = true">导入词库</el-button>
        </el-empty>
      </div>
    </div>
    
    <!-- 导入词库弹窗 -->
    <el-dialog 
      v-model="showImportDialog" 
      title="导入词库" 
      width="550px"
      :close-on-click-modal="false"
    >
      <el-form :model="importForm" :rules="importRules" ref="importFormRef" label-width="100px">
        <el-form-item label="词库ID" prop="bookId">
          <el-input 
            v-model="importForm.bookId" 
            placeholder="如: CET4_custom, TOEFL_v2"
          >
            <template #prepend>ID</template>
          </el-input>
          <div class="form-tip">唯一标识，只能包含字母、数字和下划线</div>
        </el-form-item>
        
        <el-form-item label="词库名称" prop="bookName">
          <el-input v-model="importForm.bookName" placeholder="请输入词库名称，如：四级核心词汇" />
        </el-form-item>
        
        <el-form-item label="标签">
          <el-input v-model="importForm.tags" placeholder="多个标签用逗号分隔，如：CET4,四级,核心词" />
        </el-form-item>
        
        <el-form-item label="词库文件" prop="file">
          <el-upload
            ref="uploadRef"
            class="upload-area"
            drag
            :auto-upload="false"
            :limit="1"
            :on-change="handleFileChange"
            :on-remove="handleFileRemove"
            :on-exceed="handleExceed"
            accept=".csv,.xlsx,.xls"
          >
            <el-icon class="upload-icon"><UploadFilled /></el-icon>
            <div class="upload-text">
              将文件拖到此处，或<em>点击上传</em>
            </div>
            <template #tip>
              <div class="upload-tip">
                <p>支持 CSV、Excel (.xlsx) 格式</p>
                <p>CSV格式必须包含表头：word, definition_cn（至少这两列）</p>
                <p>可选列：uk_phonetic, us_phonetic, example_sentence, example_translation, difficulty</p>
              </div>
            </template>
          </el-upload>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="closeImportDialog">取消</el-button>
        <el-button type="primary" @click="handleImport" :loading="importing">
          {{ importing ? '导入中...' : '开始导入' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, reactive } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Upload, Download, Delete, Collection, Reading, 
  TrendCharts, Notebook, UploadFilled 
} from '@element-plus/icons-vue'
import { adminApi } from '@/api/admin'

const loading = ref(false)
const importing = ref(false)
const showImportDialog = ref(false)
const uploadRef = ref(null)
const importFormRef = ref(null)

const wordStats = ref({
  totalBooks: 0,
  totalWords: 0,
  learnedToday: 0
})

const wordbooks = ref([])

const importForm = reactive({
  bookId: '',
  bookName: '',
  tags: '',
  file: null
})

const importRules = {
  bookId: [
    { required: true, message: '请输入词库ID', trigger: 'blur' },
    { pattern: /^[a-zA-Z0-9_]+$/, message: '只能包含字母、数字和下划线', trigger: 'blur' }
  ],
  bookName: [
    { required: true, message: '请输入词库名称', trigger: 'blur' }
  ]
}

// 解析标签字符串
const parseTagString = (tags) => {
  if (!tags) return []
  return tags.split(',').map(t => t.trim()).filter(t => t)
}

// 获取词库列表
const fetchWordbooks = async () => {
  loading.value = true
  try {
    const data = await adminApi.getWordbooks()
    wordbooks.value = data.books || []
    wordStats.value = {
      totalBooks: data.totalBooks || wordbooks.value.length,
      totalWords: data.totalWords || 0,
      learnedToday: data.learnedToday || 0
    }
  } catch (error) {
    console.error('获取词库列表失败:', error)
    ElMessage.error('获取词库列表失败')
  } finally {
    loading.value = false
  }
}

// 导出词库
const exportWordbook = async (book) => {
  try {
    const token = localStorage.getItem('token')
    const url = `/api/admin/wordbooks/${book.book_id}/export`
    
    const response = await fetch(url, {
      headers: { 'Authorization': `Bearer ${token}` }
    })
    
    if (!response.ok) {
      throw new Error('导出失败')
    }
    
    const blob = await response.blob()
    const downloadUrl = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = downloadUrl
    a.download = `${book.book_id}.csv`
    document.body.appendChild(a)
    a.click()
    document.body.removeChild(a)
    window.URL.revokeObjectURL(downloadUrl)
    
    ElMessage.success('导出成功')
  } catch (error) {
    console.error('导出失败:', error)
    ElMessage.error('导出失败')
  }
}

// 删除词库
const deleteWordbook = async (book) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除词库 "${book.book_name}" 吗？该操作将删除所有 ${book.word_count} 个单词及相关学习记录，此操作不可恢复！`,
      '删除确认',
      { 
        confirmButtonText: '确认删除', 
        cancelButtonText: '取消', 
        type: 'warning',
        confirmButtonClass: 'el-button--danger'
      }
    )
    
    await adminApi.deleteWordbook(book.book_id)
    ElMessage.success('删除成功')
    fetchWordbooks()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error(e.response?.data?.detail || '删除失败')
    }
  }
}

// 下载导入模板
const downloadTemplate = () => {
  const csvContent = `word,definition_cn,uk_phonetic,us_phonetic,example_sentence,example_translation,difficulty
apple,苹果,ˈæpl,ˈæpl,I eat an apple every day.,我每天吃一个苹果。,1
abandon,放弃；抛弃,əˈbændən,əˈbændən,Don't abandon your dreams.,不要放弃你的梦想。,3
abundant,丰富的；充裕的,əˈbʌndənt,əˈbʌndənt,We have abundant resources.,我们有丰富的资源。,4`
  
  const blob = new Blob(['\ufeff' + csvContent], { type: 'text/csv;charset=utf-8' })
  const url = window.URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'wordbook_template.csv'
  document.body.appendChild(a)
  a.click()
  document.body.removeChild(a)
  window.URL.revokeObjectURL(url)
  
  ElMessage.success('模板下载成功')
}

// 文件选择
const handleFileChange = (file) => {
  const ext = file.name.split('.').pop().toLowerCase()
  
  if (!['csv', 'xlsx', 'xls'].includes(ext)) {
    ElMessage.error('只支持 CSV 和 Excel 格式文件')
    uploadRef.value?.clearFiles()
    return
  }
  
  importForm.file = file.raw
  
  // 自动从文件名生成词库ID和名称
  if (!importForm.bookId) {
    const baseName = file.name.replace(/\.(csv|xlsx|xls)$/i, '')
    importForm.bookId = baseName.replace(/[^a-zA-Z0-9_]/g, '_')
  }
  if (!importForm.bookName) {
    importForm.bookName = file.name.replace(/\.(csv|xlsx|xls)$/i, '')
  }
}

const handleFileRemove = () => {
  importForm.file = null
}

const handleExceed = () => {
  ElMessage.warning('只能上传一个文件')
}

// 关闭导入弹窗
const closeImportDialog = () => {
  showImportDialog.value = false
  importForm.bookId = ''
  importForm.bookName = ''
  importForm.tags = ''
  importForm.file = null
  uploadRef.value?.clearFiles()
  importFormRef.value?.resetFields()
}

// 导入词库
const handleImport = async () => {
  const valid = await importFormRef.value?.validate().catch(() => false)
  if (!valid) return
  
  if (!importForm.file) {
    ElMessage.warning('请选择要上传的文件')
    return
  }
  
  importing.value = true
  try {
    const formData = new FormData()
    formData.append('file', importForm.file)
    formData.append('book_id', importForm.bookId)
    formData.append('book_name', importForm.bookName)
    formData.append('tags', importForm.tags)
    
    const result = await adminApi.importWordbook(formData)
    
    ElMessage.success(result.message || `成功导入 ${result.count} 个单词`)
    
    if (result.errors && result.errors.length > 0) {
      console.warn('导入警告:', result.errors)
    }
    
    closeImportDialog()
    fetchWordbooks()
  } catch (error) {
    console.error('导入失败:', error)
    ElMessage.error(error.response?.data?.detail || '导入失败，请检查文件格式')
  } finally {
    importing.value = false
  }
}

onMounted(() => {
  fetchWordbooks()
})
</script>

<style scoped>
.words-management {
  display: flex;
  flex-direction: column;
  gap: 24px;
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.stat-card {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.04);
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

.stat-icon.books {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.stat-icon.words {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  color: white;
}

.stat-icon.today {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: white;
}

.stat-value {
  font-size: 28px;
  font-weight: 600;
  color: #333;
}

.stat-label {
  font-size: 14px;
  color: #999;
  margin-top: 4px;
}

.wordbooks-section {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.04);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-header h3 {
  font-size: 18px;
  font-weight: 600;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 12px;
}

.book-name {
  display: flex;
  align-items: center;
  gap: 8px;
}

.book-icon {
  color: #667eea;
}

.user-count {
  color: #666;
}

.tag-item {
  margin-right: 4px;
  margin-bottom: 2px;
}

.no-tag {
  color: #ccc;
}

.empty-tip {
  padding: 40px 0;
}

/* 导入弹窗样式 */
.form-tip {
  font-size: 12px;
  color: #999;
  margin-top: 4px;
}

.upload-area {
  width: 100%;
}

.upload-area :deep(.el-upload-dragger) {
  width: 100%;
  padding: 30px 20px;
}

.upload-icon {
  font-size: 48px;
  color: #c0c4cc;
  margin-bottom: 16px;
}

.upload-text {
  font-size: 14px;
  color: #606266;
}

.upload-text em {
  color: #409eff;
  font-style: normal;
}

.upload-tip {
  font-size: 12px;
  color: #999;
  line-height: 1.8;
  margin-top: 12px;
}

.upload-tip p {
  margin: 0;
}
</style>
