<template>
  <div class="learn-page">
    <!-- 加载状态 -->
    <div v-if="loading" class="loading-state">
      <el-icon class="loading-icon"><Loading /></el-icon>
      <p>正在加载单词...</p>
    </div>

    <!-- 无单词状态 -->
    <div v-else-if="words.length === 0" class="empty-state">
      <div class="empty-icon">📚</div>
      <h2>该词库已学完！</h2>
      <p>可以换一个词库继续学习</p>
      <el-button type="primary" size="large" @click="router.push('/words')">
        返回词库
      </el-button>
    </div>

    <!-- 学习完成状态 -->
    <div v-else-if="isCompleted" class="complete-state">
      <div class="complete-icon">🎊</div>
      <h2>本轮学习完成！</h2>
      <div class="stats-summary">
        <div class="stat-item">
          <span class="stat-value">{{ learnedCount }}</span>
          <span class="stat-label">学习单词</span>
        </div>
      </div>
      <div class="complete-actions">
        <el-button @click="loadMoreWords">继续学习</el-button>
        <el-button type="primary" @click="router.push('/words/review')">去复习</el-button>
      </div>
    </div>

    <!-- 学习界面 -->
    <div v-else class="learn-container">
      <!-- 顶部信息 -->
      <div class="top-info">
        <el-button text @click="router.back()">
          <el-icon><ArrowLeft /></el-icon> 返回
        </el-button>
        <span class="progress-text">{{ currentIndex + 1 }} / {{ words.length }}</span>
        <span class="book-name">{{ bookName }}</span>
      </div>

      <!-- 进度条 -->
      <el-progress 
        :percentage="progressPercent" 
        :stroke-width="6"
        :show-text="false"
        class="progress-bar"
      />

      <!-- 单词展示卡片 -->
      <div class="word-display">
        <div class="word-header">
          <h1 class="word-text">{{ currentWord.word }}</h1>
          <el-button 
            type="primary" 
            circle 
            size="large"
            @click="playAudio"
          >
            <el-icon size="24"><Headset /></el-icon>
          </el-button>
        </div>
        
        <div class="phonetic-row">
          <span class="phonetic">🇬🇧 {{ currentWord.uk_phonetic }}</span>
          <span class="phonetic">🇺🇸 {{ currentWord.us_phonetic }}</span>
        </div>
      </div>

      <!-- 释义区域 -->
      <div class="meaning-section">
        <div class="meaning-main">
          <div class="meaning-cn">{{ currentWord.definition_cn }}</div>
          <div class="meaning-en" v-if="currentWord.definition">{{ currentWord.definition }}</div>
        </div>
      </div>

      <!-- 例句区域 -->
      <div class="example-section" v-if="currentWord.example_sentence">
        <h4>📝 例句</h4>
        <p class="example-en">{{ currentWord.example_sentence }}</p>
        <p class="example-cn">{{ currentWord.example_translation }}</p>
      </div>

      <!-- 短语区域 -->
      <div class="phrases-section" v-if="currentWord.phrases">
        <h4>💬 常用短语</h4>
        <pre class="phrases-text">{{ currentWord.phrases }}</pre>
      </div>

      <!-- 操作按钮 -->
      <div class="action-buttons">
        <el-button 
          class="know-btn"
          type="success"
          size="large"
          @click="handleKnow"
        >
          <el-icon><Check /></el-icon>
          认识，下一个
        </el-button>
        <el-button 
          class="add-btn"
          type="primary"
          size="large"
          @click="handleAddToReview"
        >
          <el-icon><Plus /></el-icon>
          加入复习
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Loading, Headset, ArrowLeft, Check, Plus } from '@element-plus/icons-vue'
import { wordApi } from '@/api/words'
import { learningApi } from '@/api/learning'

const router = useRouter()
const route = useRoute()

// 状态
const loading = ref(true)
const words = ref([])
const currentIndex = ref(0)
const isCompleted = ref(false)
const learnedCount = ref(0)
const bookName = ref('')

// 学习计时器
const startTime = ref(null)
let durationInterval = null

// 从路由获取参数
const bookId = computed(() => route.query.book_id)
const mode = computed(() => route.query.mode || 'new')

// 计算属性
const currentWord = computed(() => {
  if (words.value.length === 0) return null
  return words.value[currentIndex.value]
})

const progressPercent = computed(() => {
  if (words.value.length === 0) return 0
  return Math.round(((currentIndex.value + 1) / words.value.length) * 100)
})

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

// 加载单词
const loadWords = async () => {
  if (!bookId.value) {
    ElMessage.warning('请先选择词库')
    router.push('/words')
    return
  }

  loading.value = true
  try {
    let res
    if (mode.value === 'random') {
      res = await wordApi.getRandomWords(bookId.value, 20)
    } else {
      res = await wordApi.getNewWords(bookId.value, 20)
    }
    words.value = res  // request.js已处理，直接是数据

    // 获取词库名称
    const booksRes = await wordApi.getBooks()
    const book = booksRes.find(b => b.book_id === bookId.value)  // 直接是数据
    bookName.value = book?.book_name || bookId.value
    
    // 开始计时
    startTime.value = Date.now()
  } catch (error) {
    console.error('加载单词失败', error)
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

// 加载更多
const loadMoreWords = () => {
  currentIndex.value = 0
  isCompleted.value = false
  loadWords()
}

// 播放发音
const playAudio = () => {
  if (!currentWord.value) return
  const audio = new Audio(`https://dict.youdao.com/dictvoice?audio=${currentWord.value.word}&type=2`)
  audio.play()
}

// 认识，下一个
const handleKnow = async () => {
  if (!currentWord.value) return
  
  try {
    // 即使认识也要创建学习记录，这样下次就不会再显示了
    await wordApi.learnWord(currentWord.value.id)
    learnedCount.value++
    nextWord()
  } catch (error) {
    // 如果已经学习过了，直接跳过错误提示
    learnedCount.value++
    nextWord()
  }
}

// 加入复习列表
const handleAddToReview = async () => {
  if (!currentWord.value) return
  
  try {
    await wordApi.learnWord(currentWord.value.id)
    ElMessage.success('已加入复习列表')
    learnedCount.value++
    nextWord()
  } catch (error) {
    ElMessage.error('添加失败')
  }
}

// 下一个单词
const nextWord = () => {
  if (currentIndex.value < words.value.length - 1) {
    currentIndex.value++
    // 自动播放发音
    setTimeout(playAudio, 300)
  } else {
    isCompleted.value = true
    // 学习完成时记录时长
    recordStudyDuration()
  }
}

onMounted(() => {
  loadWords()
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
.learn-page {
  min-height: calc(100vh - 120px);
  padding: 20px;
  max-width: 700px;
  margin: 0 auto;
}

/* 加载和空状态 */
.loading-state,
.empty-state,
.complete-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px;
  text-align: center;
}

.loading-icon {
  font-size: 48px;
  color: #409eff;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

.empty-icon,
.complete-icon {
  font-size: 80px;
  margin-bottom: 20px;
}

.empty-state h2,
.complete-state h2 {
  color: #303133;
  margin-bottom: 12px;
}

.stats-summary {
  margin: 30px 0;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stat-item .stat-value {
  font-size: 48px;
  font-weight: 700;
  color: #67c23a;
}

.stat-item .stat-label {
  font-size: 16px;
  color: #909399;
}

.complete-actions {
  display: flex;
  gap: 16px;
}

/* 学习容器 */
.learn-container {
  background: white;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
}

/* 顶部信息 */
.top-info {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.progress-text {
  font-size: 14px;
  color: #909399;
}

.book-name {
  font-size: 14px;
  color: #409eff;
  background: #ecf5ff;
  padding: 4px 12px;
  border-radius: 20px;
}

.progress-bar {
  margin-bottom: 30px;
}

/* 单词展示 */
.word-display {
  text-align: center;
  padding: 20px 0;
  border-bottom: 1px solid #ebeef5;
  margin-bottom: 24px;
}

.word-header {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 16px;
  margin-bottom: 12px;
}

.word-text {
  font-size: 42px;
  font-weight: 700;
  color: #303133;
  margin: 0;
}

.phonetic-row {
  display: flex;
  justify-content: center;
  gap: 24px;
}

.phonetic {
  font-size: 16px;
  color: #909399;
}

/* 释义区域 */
.meaning-section {
  padding: 20px;
  background: linear-gradient(135deg, #667eea15 0%, #764ba215 100%);
  border-radius: 12px;
  margin-bottom: 20px;
}

.meaning-cn {
  font-size: 24px;
  font-weight: 600;
  color: #303133;
  text-align: center;
  margin-bottom: 8px;
}

.meaning-en {
  font-size: 14px;
  color: #909399;
  text-align: center;
  font-style: italic;
}

/* 例句区域 */
.example-section {
  margin-bottom: 20px;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
}

.example-section h4 {
  margin: 0 0 12px 0;
  color: #409eff;
  font-size: 14px;
}

.example-en {
  font-size: 15px;
  color: #303133;
  margin: 0 0 6px 0;
  line-height: 1.6;
}

.example-cn {
  font-size: 14px;
  color: #909399;
  margin: 0;
}

/* 短语区域 */
.phrases-section {
  margin-bottom: 24px;
}

.phrases-section h4 {
  margin: 0 0 12px 0;
  color: #e6a23c;
  font-size: 14px;
}

.phrases-text {
  font-size: 14px;
  color: #606266;
  line-height: 1.8;
  margin: 0;
  white-space: pre-wrap;
  font-family: inherit;
}

/* 操作按钮 */
.action-buttons {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.action-buttons .el-button {
  height: 50px;
  font-size: 16px;
  border-radius: 12px;
}

.know-btn {
  background: linear-gradient(135deg, #67c23a 0%, #5daf34 100%);
  border: none;
}

.add-btn {
  background: linear-gradient(135deg, #409eff 0%, #3a8ee6 100%);
  border: none;
}
</style>
