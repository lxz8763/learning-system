<template>
  <div class="document-assistant">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-left">
        <h1>📚 资料助手</h1>
        <p class="subtitle">上传教材、课件、作业，AI帮你提取重点、生成笔记</p>
      </div>
      <div class="header-right">
        <el-upload
          ref="uploadRef"
          :show-file-list="false"
          :before-upload="beforeUpload"
          :http-request="handleUpload"
          accept=".pdf,.pptx,.ppt,.docx,.doc,.txt,.md"
        >
          <el-button type="primary" :icon="Upload">
            上传文件
          </el-button>
        </el-upload>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-row">
      <div class="stat-card">
        <div class="stat-icon blue">
          <el-icon><Document /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.total_documents }}</div>
          <div class="stat-label">总文档数</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon green">
          <el-icon><CircleCheck /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.completed_documents }}</div>
          <div class="stat-label">已解析</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon purple">
          <el-icon><MagicStick /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.analyzed_documents }}</div>
          <div class="stat-label">已分析</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon orange">
          <el-icon><Files /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ Object.keys(stats.by_type || {}).length }}</div>
          <div class="stat-label">文件类型</div>
        </div>
      </div>
    </div>

    <!-- 主内容区 -->
    <div class="main-content">
      <!-- 文档列表 -->
      <div class="document-list" :class="{ 'with-detail': selectedDoc }">
        <div class="list-header">
          <span class="list-title">📁 我的文档</span>
          <el-select v-model="filterSubject" placeholder="全部学科" clearable size="small" style="width: 120px">
            <el-option label="高等数学" value="高等数学" />
            <el-option label="线性代数" value="线性代数" />
            <el-option label="大学英语" value="大学英语" />
            <el-option label="计算机" value="计算机" />
            <el-option label="其他" value="其他" />
          </el-select>
        </div>

        <div v-if="loading" class="loading-state">
          <el-icon class="is-loading"><Loading /></el-icon>
          <span>加载中...</span>
        </div>

        <div v-else-if="documents.length === 0" class="empty-state">
          <el-empty description="暂无文档，点击上传按钮添加">
            <el-upload
              :show-file-list="false"
              :before-upload="beforeUpload"
              :http-request="handleUpload"
              accept=".pdf,.pptx,.ppt,.docx,.doc,.txt,.md"
            >
              <el-button type="primary">上传第一个文档</el-button>
            </el-upload>
          </el-empty>
        </div>

        <div v-else class="doc-items">
          <div
            v-for="doc in documents"
            :key="doc.id"
            class="doc-item"
            :class="{ active: selectedDoc?.id === doc.id }"
            @click="selectDocument(doc)"
          >
            <div class="doc-icon" :class="getFileTypeClass(doc.file_type)">
              {{ getFileIcon(doc.file_type) }}
            </div>
            <div class="doc-info">
              <div class="doc-title">{{ doc.title || doc.filename }}</div>
              <div class="doc-meta">
                <span>{{ formatFileSize(doc.file_size) }}</span>
                <span>{{ doc.page_count }}页</span>
                <span>{{ formatDate(doc.created_at) }}</span>
              </div>
            </div>
            <div class="doc-status">
              <el-tag v-if="doc.status === 'processing'" type="warning" size="small">解析中</el-tag>
              <el-tag v-else-if="doc.status === 'failed'" type="danger" size="small">失败</el-tag>
              <el-tag v-else-if="doc.summary" type="success" size="small">已分析</el-tag>
              <el-tag v-else type="info" size="small">待分析</el-tag>
            </div>
          </div>
        </div>
      </div>

      <!-- 文档详情 -->
      <div v-if="selectedDoc" class="document-detail">
        <div class="detail-header">
          <div class="detail-title">
            <span class="file-icon" :class="getFileTypeClass(selectedDoc.file_type)">
              {{ getFileIcon(selectedDoc.file_type) }}
            </span>
            <div class="title-text">
              <h2>{{ selectedDoc.title || selectedDoc.filename }}</h2>
              <div class="detail-meta">
                <span>{{ selectedDoc.filename }}</span>
                <span>{{ formatFileSize(selectedDoc.file_size) }}</span>
                <span>{{ selectedDoc.page_count }}页</span>
                <span>{{ selectedDoc.word_count }}字</span>
              </div>
            </div>
          </div>
          <div class="detail-actions">
            <el-button 
              v-if="selectedDoc.status === 'completed' && !selectedDoc.summary"
              type="primary" 
              :icon="MagicStick"
              :loading="analyzing"
              @click="analyzeDocument"
            >
              AI分析
            </el-button>
            <el-button
              v-if="selectedDoc.summary"
              type="success"
              :icon="Notebook"
              @click="generateNote"
            >
              生成笔记
            </el-button>
            <el-button :icon="Delete" @click="deleteDocument">删除</el-button>
            <el-button :icon="Close" @click="selectedDoc = null">关闭</el-button>
          </div>
        </div>

        <!-- 标签页 -->
        <el-tabs v-model="activeTab" class="detail-tabs">
          <!-- 摘要与重点 -->
          <el-tab-pane label="📝 摘要与重点" name="summary">
            <div v-if="selectedDoc.status === 'processing'" class="processing-state">
              <el-icon class="is-loading"><Loading /></el-icon>
              <p>文档正在解析中，请稍候...</p>
            </div>
            <div v-else-if="selectedDoc.status === 'failed'" class="error-state">
              <el-icon><WarningFilled /></el-icon>
              <p>解析失败：{{ selectedDoc.error_message }}</p>
            </div>
            <div v-else-if="!selectedDoc.summary" class="no-analysis">
              <el-icon><QuestionFilled /></el-icon>
              <p>尚未进行AI分析</p>
              <el-button type="primary" @click="analyzeDocument" :loading="analyzing">
                开始AI分析
              </el-button>
            </div>
            <div v-else class="analysis-result">
              <div class="summary-section">
                <h3>📌 文档摘要</h3>
                <div class="summary-content">{{ selectedDoc.summary }}</div>
              </div>
              <div v-if="selectedDoc.key_points?.length" class="keypoints-section">
                <h3>🎯 重点内容</h3>
                <div class="keypoints-list">
                  <div v-for="(point, index) in selectedDoc.key_points" :key="index" class="keypoint-item">
                    <div class="keypoint-title">
                      <span class="keypoint-num">{{ index + 1 }}</span>
                      {{ point.title }}
                    </div>
                    <div class="keypoint-content">{{ point.content }}</div>
                  </div>
                </div>
              </div>
            </div>
          </el-tab-pane>

          <!-- 原文内容 -->
          <el-tab-pane label="📄 原文内容" name="content">
            <div v-if="selectedDoc.content" class="content-preview">
              <pre>{{ selectedDoc.content }}</pre>
            </div>
            <div v-else class="no-content">
              <p>暂无内容</p>
            </div>
          </el-tab-pane>

          <!-- AI问答 -->
          <el-tab-pane label="💬 AI问答" name="chat">
            <div class="chat-container">
              <div class="chat-messages" ref="chatMessagesRef">
                <div v-if="conversations.length === 0" class="chat-empty">
                  <el-icon><ChatDotRound /></el-icon>
                  <p>有问题？直接问AI吧！</p>
                  <p class="chat-tips">AI会基于文档内容回答你的问题</p>
                </div>
                <div v-else>
                  <div v-for="conv in conversations" :key="conv.id" class="chat-item">
                    <div class="user-message">
                      <div class="message-avatar">🙋</div>
                      <div class="message-content">{{ conv.question }}</div>
                    </div>
                    <div class="ai-message">
                      <div class="message-avatar">🤖</div>
                      <div class="message-content">{{ conv.answer }}</div>
                    </div>
                  </div>
                </div>
              </div>
              <div class="chat-input">
                <el-input
                  v-model="question"
                  placeholder="输入问题，AI将基于文档内容回答..."
                  :disabled="selectedDoc.status !== 'completed'"
                  @keyup.enter="askQuestion"
                >
                  <template #append>
                    <el-button 
                      type="primary" 
                      :icon="Promotion" 
                      :loading="asking"
                      :disabled="!question.trim() || selectedDoc.status !== 'completed'"
                      @click="askQuestion"
                    >
                      发送
                    </el-button>
                  </template>
                </el-input>
              </div>
            </div>
          </el-tab-pane>
        </el-tabs>
      </div>

      <!-- 未选中状态 -->
      <div v-else class="no-selection">
        <div class="no-selection-content">
          <el-icon><FolderOpened /></el-icon>
          <h3>选择一个文档查看详情</h3>
          <p>支持 PDF、PPT、Word、TXT 等格式</p>
          <div class="supported-formats">
            <span class="format-tag pdf">PDF</span>
            <span class="format-tag pptx">PPT</span>
            <span class="format-tag docx">Word</span>
            <span class="format-tag txt">TXT</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 生成笔记对话框 -->
    <el-dialog v-model="noteDialogVisible" title="生成笔记" width="500px">
      <el-form :model="noteForm" label-width="80px">
        <el-form-item label="笔记标题">
          <el-input v-model="noteForm.title" placeholder="留空将使用文档标题" />
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="noteForm.category" placeholder="选择分类" style="width: 100%">
            <el-option
              v-for="cat in noteCategories"
              :key="cat.id"
              :label="`${cat.icon || '📁'} ${cat.name}`"
              :value="cat.name"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="noteDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="generatingNote" @click="confirmGenerateNote">
          生成笔记
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>import { ref, computed, onMounted, onUnmounted, watch, nextTick } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Upload, Document, CircleCheck, MagicStick, Files, Loading,
  Delete, Close, Notebook, Promotion, FolderOpened, ChatDotRound,
  WarningFilled, QuestionFilled
} from '@element-plus/icons-vue'
import request from '@/api/request'
import { learningApi } from '@/api/learning'

// 默认分类（与 Notes.vue 保持一致）
const defaultCategories = [
  { name: 'general', icon: '📋', color: '#909399' },
  { name: '课程', icon: '📚', color: '#409eff' },
  { name: '生活', icon: '🤩', color: '#67c23a' },
  { name: '技能', icon: '👍', color: '#e6a23c' }
]

// 状态
const loading = ref(false)
const analyzing = ref(false)
const asking = ref(false)
const generatingNote = ref(false)

const documents = ref([])
const selectedDoc = ref(null)
const conversations = ref([])
const question = ref('')
const activeTab = ref('summary')
const filterSubject = ref('')

const stats = ref({
  total_documents: 0,
  completed_documents: 0,
  analyzed_documents: 0,
  by_type: {}
})

// 笔记相关
const noteDialogVisible = ref(false)
const noteForm = ref({ title: '', category: "general" })
const customCategories = ref([])

// 合并默认分类和自定义分类
const noteCategories = computed(() => {
  const customNames = customCategories.value.map(c => c.name)
  // 过滤掉已存在于自定义分类中的默认分类
  const filteredDefaults = defaultCategories.filter(d => !customNames.includes(d.name))
  return [...filteredDefaults, ...customCategories.value]
})

const chatMessagesRef = ref(null)

// 获取统计信息
const fetchStats = async () => {
  try {
    const res = await request.get('/documents/stats/overview')
    stats.value = res
  } catch (error) {
    console.error('获取统计失败:', error)
  }
}

// 获取文档列表
const fetchDocuments = async () => {
  loading.value = true
  try {
    const params = {}
    if (filterSubject.value) params.subject = filterSubject.value
    const res = await request.get('/documents/list', { params })
    documents.value = res
  } catch (error) {
    console.error('获取文档列表失败:', error)
    ElMessage.error('获取文档列表失败')
  } finally {
    loading.value = false
  }
}

// 选择文档
const selectDocument = async (doc) => {
  selectedDoc.value = doc
  activeTab.value = 'summary'
  
  // 获取完整详情
  try {
    const res = await request.get(`/documents/${doc.id}`)
    selectedDoc.value = res
    
    // 获取对话历史
    const convRes = await request.get(`/documents/${doc.id}/conversations`)
    conversations.value = convRes
  } catch (error) {
    console.error('获取文档详情失败:', error)
  }
}

// 上传前检查
const beforeUpload = (file) => {
  const maxSize = 50 * 1024 * 1024 // 50MB
  if (file.size > maxSize) {
    ElMessage.error('文件大小不能超过50MB')
    return false
  }
  return true
}

// 处理上传
const handleUpload = async ({ file }) => {
  const formData = new FormData()
  formData.append('file', file)
  
  try {
    ElMessage.info('正在上传...')
    const res = await request.post('/documents/upload', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    ElMessage.success('上传成功，正在解析...')
    
    // 刷新列表
    await fetchDocuments()
    await fetchStats()
    
    // 选中新上传的文档
    selectDocument(res)
    
    // 定时刷新状态
    pollDocumentStatus(res.id)
    
  } catch (error) {
    console.error('上传失败:', error)
    ElMessage.error(error.response?.data?.detail || '上传失败')
  }
}

// 轮询文档状态
const pollDocumentStatus = (docId) => {
  const interval = setInterval(async () => {
    try {
      const res = await request.get(`/documents/${docId}`)
      if (res.status === 'completed' || res.status === 'failed') {
        clearInterval(interval)
        if (selectedDoc.value?.id === docId) {
          selectedDoc.value = res
        }
        await fetchDocuments()
        await fetchStats()
        
        if (res.status === 'completed') {
          ElMessage.success('文档解析完成')
        } else {
          ElMessage.error('文档解析失败')
        }
      }
    } catch (error) {
      clearInterval(interval)
    }
  }, 2000)
  
  // 最多轮询2分钟
  setTimeout(() => clearInterval(interval), 120000)
}

// AI分析
const analyzeDocument = async () => {
  if (!selectedDoc.value) return
  
  analyzing.value = true
  try {
    const res = await request.post(`/documents/${selectedDoc.value.id}/analyze`)
    ElMessage.success('分析完成')
    
    // 更新文档信息
    selectedDoc.value.summary = res.summary
    selectedDoc.value.key_points = res.key_points
    
    await fetchDocuments()
    await fetchStats()
  } catch (error) {
    console.error('分析失败:', error)
    ElMessage.error(error.response?.data?.detail || 'AI分析失败')
  } finally {
    analyzing.value = false
  }
}

// 问答
const askQuestion = async () => {
  if (!question.value.trim() || !selectedDoc.value) return
  
  asking.value = true
  const q = question.value
  question.value = ''
  
  try {
    const res = await request.post(`/documents/${selectedDoc.value.id}/ask`, {
      question: q
    })
    conversations.value.push(res)
    
    // 滚动到底部
    await nextTick()
    if (chatMessagesRef.value) {
      chatMessagesRef.value.scrollTop = chatMessagesRef.value.scrollHeight
    }
  } catch (error) {
    console.error('问答失败:', error)
    ElMessage.error(error.response?.data?.detail || '问答失败')
    question.value = q
  } finally {
    asking.value = false
  }
}

// 删除文档
const deleteDocument = async () => {
  if (!selectedDoc.value) return
  
  try {
    await ElMessageBox.confirm('确定要删除这个文档吗？', '删除确认', {
      type: 'warning'
    })
    
    await request.delete(`/documents/${selectedDoc.value.id}`)
    ElMessage.success('删除成功')
    
    selectedDoc.value = null
    await fetchDocuments()
    await fetchStats()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 生成笔记
const generateNote = () => {
  // 查找资料助手分类，如果不存在则使用第一个分类或 general
  const defaultCategory = noteCategories.value.find(c => c.name === '资料助手')
    || noteCategories.value.find(c => c.name === 'general')
    || noteCategories.value[0]
  
  noteForm.value = {
    title: selectedDoc.value?.title || '',
    category: defaultCategory?.name || 'general'
  }
  noteDialogVisible.value = true
}

const confirmGenerateNote = async () => {
  if (!selectedDoc.value) return
  
  generatingNote.value = true
  try {
    const res = await request.post(`/documents/${selectedDoc.value.id}/generate-note`, noteForm.value)
    ElMessage.success('笔记生成成功')
    noteDialogVisible.value = false
    
    // 跳转到笔记
    // router.push(`/notes/${res.note_id}`)
  } catch (error) {
    console.error('生成笔记失败:', error)
    ElMessage.error(error.response?.data?.detail || '生成笔记失败')
  } finally {
    generatingNote.value = false
  }
}

// 获取笔记分类（自定义分类）
const fetchNoteCategories = async () => {
  try {
    const res = await request.get('/notes/categories/list')
    customCategories.value = res || []
  } catch (error) {
    console.error('获取分类失败:', error)
    customCategories.value = []
  }
}

// 工具函数
const getFileIcon = (type) => {
  const icons = {
    pdf: '📕',
    pptx: '📊',
    ppt: '📊',
    docx: '📝',
    doc: '📝',
    txt: '📄',
    markdown: '📑'
  }
  return icons[type] || '📄'
}

const getFileTypeClass = (type) => {
  return type?.toLowerCase() || 'default'
}

const formatFileSize = (bytes) => {
  if (!bytes) return '0 B'
  const k = 1024
  const sizes = ['B', 'KB', 'MB', 'GB']
  const i = Math.floor(Math.log(bytes) / Math.log(k))
  return parseFloat((bytes / Math.pow(k, i)).toFixed(1)) + ' ' + sizes[i]
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN', { month: 'short', day: 'numeric' })
}

// 学习计时器
const startTime = ref(null)
let durationInterval = null

// 记录学习时长
const recordStudyDuration = async () => {
  if (!startTime.value) return
  
  const endTime = Date.now()
  const durationMinutes = Math.round((endTime - startTime.value) / 60000)
  
  if (durationMinutes >= 1) {
    try {
      await learningApi.recordDuration(durationMinutes)
      console.log(`已记录学习时长: ${durationMinutes} 分钟`)
    } catch (error) {
      console.error('记录学习时长失败', error)
    }
  }
  
  startTime.value = Date.now() // 重置开始时间
}

// 监听筛选变化
watch(filterSubject, fetchDocuments)

// 初始化
onMounted(() => {
  fetchStats()
  fetchDocuments()
  fetchNoteCategories()
  // 开始计时
  startTime.value = Date.now()
  // 每1分钟自动保存一次学习时长
  durationInterval = setInterval(recordStudyDuration, 60 * 1000)
})

onUnmounted(() => {
  // 组件卸载时记录时长
  recordStudyDuration()
  if (durationInterval) {
    clearInterval(durationInterval)
  }
})
</script>

<style scoped>
.document-assistant {
  padding: 24px;
  max-width: 1400px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 24px;
}

.page-header h1 {
  font-size: 28px;
  margin: 0 0 8px 0;
}

.subtitle {
  color: #666;
  margin: 0;
}

/* 统计卡片 */
.stats-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
  margin-bottom: 24px;
}

.stat-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}

.stat-icon.blue { background: #e8f4ff; color: #1890ff; }
.stat-icon.green { background: #e8fff3; color: #52c41a; }
.stat-icon.purple { background: #f3e8ff; color: #722ed1; }
.stat-icon.orange { background: #fff7e6; color: #fa8c16; }

.stat-value {
  font-size: 28px;
  font-weight: 600;
  color: #333;
}

.stat-label {
  font-size: 14px;
  color: #999;
}

/* 主内容区 */
.main-content {
  display: flex;
  gap: 24px;
  min-height: 600px;
}

.document-list {
  width: 360px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
  display: flex;
  flex-direction: column;
  transition: width 0.3s;
}

.document-list.with-detail {
  width: 320px;
}

.list-header {
  padding: 16px 20px;
  border-bottom: 1px solid #f0f0f0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.list-title {
  font-size: 16px;
  font-weight: 600;
}

.doc-items {
  flex: 1;
  overflow-y: auto;
  padding: 8px;
}

.doc-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.doc-item:hover {
  background: #f5f7fa;
}

.doc-item.active {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
}

.doc-item.active .doc-meta,
.doc-item.active .doc-status .el-tag {
  color: rgba(255,255,255,0.8);
}

.doc-icon {
  width: 40px;
  height: 40px;
  border-radius: 8px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  background: #f5f5f5;
}

.doc-icon.pdf { background: #ffebee; }
.doc-icon.pptx, .doc-icon.ppt { background: #fff3e0; }
.doc-icon.docx, .doc-icon.doc { background: #e3f2fd; }
.doc-icon.txt, .doc-icon.markdown { background: #f5f5f5; }

.doc-info {
  flex: 1;
  min-width: 0;
}

.doc-title {
  font-weight: 500;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.doc-meta {
  font-size: 12px;
  color: #999;
  display: flex;
  gap: 8px;
  margin-top: 4px;
}

/* 文档详情 */
.document-detail {
  flex: 1;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.detail-header {
  padding: 20px;
  border-bottom: 1px solid #f0f0f0;
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.detail-title {
  display: flex;
  gap: 16px;
  align-items: flex-start;
}

.file-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
}

.title-text h2 {
  margin: 0 0 8px 0;
  font-size: 20px;
}

.detail-meta {
  display: flex;
  gap: 16px;
  font-size: 14px;
  color: #999;
}

.detail-tabs {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.detail-tabs :deep(.el-tabs__content) {
  flex: 1;
  overflow-y: auto;
  padding: 20px;
}

/* 分析结果 */
.analysis-result {
  padding: 0;
}

.summary-section, .keypoints-section {
  margin-bottom: 24px;
}

.summary-section h3, .keypoints-section h3 {
  font-size: 16px;
  margin: 0 0 12px 0;
  color: #333;
}

.summary-content {
  background: #f8f9fa;
  padding: 16px;
  border-radius: 8px;
  line-height: 1.8;
  color: #555;
}

.keypoints-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.keypoint-item {
  background: #fff;
  border: 1px solid #e8e8e8;
  border-radius: 8px;
  padding: 16px;
}

.keypoint-title {
  font-weight: 600;
  color: #333;
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 8px;
}

.keypoint-num {
  width: 24px;
  height: 24px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 12px;
}

.keypoint-content {
  color: #666;
  line-height: 1.6;
  padding-left: 32px;
}

/* 原文内容 */
.content-preview {
  background: #f8f9fa;
  border-radius: 8px;
  padding: 16px;
  max-height: 500px;
  overflow-y: auto;
}

.content-preview pre {
  margin: 0;
  white-space: pre-wrap;
  word-break: break-word;
  font-family: inherit;
  line-height: 1.8;
}

/* 聊天区域 */
.chat-container {
  display: flex;
  flex-direction: column;
  height: 450px;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
}

.chat-empty {
  height: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  color: #999;
}

.chat-empty .el-icon {
  font-size: 48px;
  margin-bottom: 16px;
  color: #ddd;
}

.chat-tips {
  font-size: 12px;
  color: #bbb;
}

.chat-item {
  margin-bottom: 16px;
}

.user-message, .ai-message {
  display: flex;
  gap: 12px;
  margin-bottom: 12px;
}

.user-message {
  flex-direction: row-reverse;
}

.message-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: #f5f5f5;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  flex-shrink: 0;
}

.user-message .message-content {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: #fff;
}

.ai-message .message-content {
  background: #f5f5f5;
  color: #333;
}

.message-content {
  max-width: 70%;
  padding: 12px 16px;
  border-radius: 12px;
  line-height: 1.6;
}

.chat-input {
  padding: 16px;
  border-top: 1px solid #f0f0f0;
}

/* 空状态 */
.no-selection {
  flex: 1;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
  display: flex;
  align-items: center;
  justify-content: center;
}

.no-selection-content {
  text-align: center;
  color: #999;
}

.no-selection-content .el-icon {
  font-size: 64px;
  color: #ddd;
  margin-bottom: 16px;
}

.no-selection-content h3 {
  margin: 0 0 8px 0;
  color: #666;
}

.supported-formats {
  margin-top: 24px;
  display: flex;
  gap: 12px;
  justify-content: center;
}

.format-tag {
  padding: 6px 16px;
  border-radius: 20px;
  font-size: 12px;
  font-weight: 500;
}

.format-tag.pdf { background: #ffebee; color: #c62828; }
.format-tag.pptx { background: #fff3e0; color: #ef6c00; }
.format-tag.docx { background: #e3f2fd; color: #1565c0; }
.format-tag.txt { background: #f5f5f5; color: #616161; }

/* 加载状态 */
.loading-state, .empty-state, .processing-state, .error-state, .no-analysis, .no-content {
  padding: 60px 20px;
  text-align: center;
  color: #999;
}

.processing-state .el-icon, .loading-state .el-icon {
  font-size: 32px;
  color: #1890ff;
  margin-bottom: 12px;
}

.error-state .el-icon {
  font-size: 32px;
  color: #ff4d4f;
  margin-bottom: 12px;
}

.no-analysis .el-icon {
  font-size: 48px;
  color: #ddd;
  margin-bottom: 16px;
}

@media (max-width: 1200px) {
  .stats-row {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .main-content {
    flex-direction: column;
  }
  
  .document-list, .document-list.with-detail {
    width: 100%;
    max-height: 300px;
  }
}
</style>
