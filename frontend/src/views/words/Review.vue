<template>
  <div class="review-page">
    <!-- 加载状态 -->
    <div v-if="loading" class="loading-state">
      <el-icon class="loading-icon"><Loading /></el-icon>
      <p>正在加载单词...</p>
    </div>

    <!-- 无单词状态 -->
    <div v-else-if="words.length === 0" class="empty-state">
      <div class="empty-icon">🎉</div>
      <h2>太棒了！</h2>
      <p>今日没有需要复习的单词</p>
      <el-button type="primary" size="large" @click="router.push('/words')">
        去学习新词
      </el-button>
    </div>

    <!-- 复习完成状态 -->
    <div v-else-if="isCompleted" class="complete-state">
      <div class="complete-icon">🏆</div>
      <h2>复习完成！</h2>
      <div class="stats-summary">
        <div class="stat-item">
          <span class="stat-value">{{ reviewStats.total }}</span>
          <span class="stat-label">总复习</span>
        </div>
        <div class="stat-item correct">
          <span class="stat-value">{{ reviewStats.correct }}</span>
          <span class="stat-label">认识</span>
        </div>
        <div class="stat-item wrong">
          <span class="stat-value">{{ reviewStats.wrong }}</span>
          <span class="stat-label">不认识</span>
        </div>
        <div class="stat-item">
          <span class="stat-value">{{ reviewStats.accuracy }}%</span>
          <span class="stat-label">正确率</span>
        </div>
      </div>
      <div class="complete-actions">
        <el-button @click="resetReview">重新复习</el-button>
        <el-button type="primary" @click="router.push('/words')">继续学习</el-button>
      </div>
    </div>

    <!-- 复习界面 -->
    <div v-else class="review-container">
      <!-- 进度条 -->
      <div class="progress-bar">
        <div class="progress-info">
          <span>进度: {{ currentIndex + 1 }} / {{ words.length }}</span>
          <span class="accuracy">正确率: {{ currentAccuracy }}%</span>
        </div>
        <el-progress 
          :percentage="progressPercent" 
          :stroke-width="8"
          :show-text="false"
        />
      </div>

      <!-- 单词卡片 -->
      <div 
        class="word-card-container"
        @click="flipCard"
      >
        <div class="word-card" :class="{ flipped: isFlipped }">
          <!-- 正面 - 显示单词 -->
          <div class="card-front">
            <div class="word-text">{{ currentWord.word }}</div>
            <div class="word-phonetic">
              <span>🇺🇸 {{ currentWord.us_phonetic }}</span>
              <el-button 
                type="primary" 
                size="small" 
                circle 
                @click.stop="playAudio"
              >
                <el-icon><Headset /></el-icon>
              </el-button>
            </div>
            <div class="hint-text">点击卡片查看释义</div>
          </div>

          <!-- 背面 - 显示释义 -->
          <div class="card-back">
            <div class="word-text">{{ currentWord.word }}</div>
            <div class="word-phonetic">{{ currentWord.us_phonetic }}</div>
            <div class="divider"></div>
            <div class="meaning-cn">{{ currentWord.definition_cn }}</div>
            <div class="meaning-en" v-if="currentWord.definition">{{ currentWord.definition }}</div>
            <div class="example" v-if="currentWord.example_sentence">
              <p class="example-en">{{ currentWord.example_sentence }}</p>
              <p class="example-cn">{{ currentWord.example_translation }}</p>
            </div>
          </div>
        </div>
      </div>

      <!-- 操作按钮 -->
      <div class="action-buttons" v-show="isFlipped">
        <el-button 
          class="action-btn wrong-btn"
          size="large"
          @click="handleAnswer(1)"
        >
          <span class="btn-icon">❌</span>
          <span class="btn-text">不认识</span>
          <span class="btn-hint">10分钟后复习</span>
        </el-button>
        
        <el-button 
          class="action-btn vague-btn"
          size="large"
          @click="handleAnswer(3)"
        >
          <span class="btn-icon">🤔</span>
          <span class="btn-text">模糊</span>
          <span class="btn-hint">1天后复习</span>
        </el-button>
        
        <el-button 
          class="action-btn correct-btn"
          size="large"
          @click="handleAnswer(4)"
        >
          <span class="btn-icon">✅</span>
          <span class="btn-text">认识</span>
          <span class="btn-hint">{{ getNextReviewHint(4) }}</span>
        </el-button>
        
        <el-button 
          class="action-btn easy-btn"
          size="large"
          @click="handleAnswer(5)"
        >
          <span class="btn-icon">💯</span>
          <span class="btn-text">太简单</span>
          <span class="btn-hint">{{ getNextReviewHint(5) }}</span>
        </el-button>
      </div>

      <!-- 未翻转时的提示 -->
      <div class="flip-hint" v-show="!isFlipped">
        <el-button type="primary" size="large" @click="flipCard">
          显示答案
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Loading, Headset } from '@element-plus/icons-vue'
import { wordApi } from '@/api/words'
import { learningApi } from '@/api/learning'

const router = useRouter()

// 状态
const loading = ref(true)
const words = ref([])
const currentIndex = ref(0)
const isFlipped = ref(false)
const isCompleted = ref(false)

// 学习计时器
const startTime = ref(null)
let durationInterval = null

// 统计
const reviewStats = ref({
  total: 0,
  correct: 0,
  wrong: 0,
  accuracy: 0
})

// 计算属性
const currentWord = computed(() => {
  if (words.value.length === 0) return null
  const item = words.value[currentIndex.value]
  return item?.word || item
})

const progressPercent = computed(() => {
  if (words.value.length === 0) return 0
  return Math.round((currentIndex.value / words.value.length) * 100)
})

const currentAccuracy = computed(() => {
  if (reviewStats.value.total === 0) return 100
  return Math.round((reviewStats.value.correct / reviewStats.value.total) * 100)
})

// 记录学习时长
const recordStudyDuration = async () => {
  if (!startTime.value) return
  
  const endTime = Date.now()
  const durationMinutes = Math.round((endTime - startTime.value) / 60000)
  
  if (durationMinutes >= 1) {
    try {
      await learningApi.recordDuration(durationMinutes)
      console.log(`已记录复习时长: ${durationMinutes} 分钟`)
    } catch (error) {
      console.error('记录学习时长失败', error)
    }
  }
  
  startTime.value = Date.now()
}

// 加载待复习单词
const loadReviewWords = async () => {
  loading.value = true
  try {
    const res = await wordApi.getTodayReviewWords(30)
    words.value = res  // request.js已处理，直接是数据
    
    // 开始计时
    startTime.value = Date.now()
  } catch (error) {
    console.error('加载复习单词失败', error)
    ElMessage.error('加载失败，请重试')
  } finally {
    loading.value = false
  }
}

// 翻转卡片
const flipCard = () => {
  isFlipped.value = !isFlipped.value
}

// 播放发音
const playAudio = () => {
  if (!currentWord.value) return
  const audio = new Audio(`https://dict.youdao.com/dictvoice?audio=${currentWord.value.word}&type=2`)
  audio.play()
}

// 处理答案
const handleAnswer = async (quality) => {
  if (!currentWord.value) return

  reviewStats.value.total++
  
  if (quality >= 3) {
    reviewStats.value.correct++
  } else {
    reviewStats.value.wrong++
  }

  try {
    await wordApi.reviewWord(currentWord.value.id, quality)
  } catch (error) {
    console.error('提交复习结果失败', error)
  }

  // 下一个单词
  nextWord()
}

// 下一个单词
const nextWord = () => {
  isFlipped.value = false
  
  if (currentIndex.value < words.value.length - 1) {
    currentIndex.value++
  } else {
    // 完成所有复习
    isCompleted.value = true
    reviewStats.value.accuracy = currentAccuracy.value
    // 记录学习时长
    recordStudyDuration()
  }
}

// 重置复习
const resetReview = () => {
  currentIndex.value = 0
  isFlipped.value = false
  isCompleted.value = false
  reviewStats.value = { total: 0, correct: 0, wrong: 0, accuracy: 0 }
  loadReviewWords()
}

// 获取下次复习提示
const getNextReviewHint = (quality) => {
  const hints = {
    3: '1天后',
    4: '3天后',
    5: '7天后'
  }
  return hints[quality] + '复习'
}

onMounted(() => {
  loadReviewWords()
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
.review-page {
  min-height: calc(100vh - 120px);
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px;
}

/* 加载状态 */
.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 400px;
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

/* 空状态 */
.empty-state,
.complete-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 60px;
  text-align: center;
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

.empty-state p,
.complete-state p {
  color: #909399;
  margin-bottom: 24px;
}

/* 完成统计 */
.stats-summary {
  display: flex;
  gap: 40px;
  margin: 30px 0;
}

.stat-item {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.stat-item .stat-value {
  font-size: 36px;
  font-weight: 700;
  color: #303133;
}

.stat-item.correct .stat-value {
  color: #67c23a;
}

.stat-item.wrong .stat-value {
  color: #f56c6c;
}

.stat-item .stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 4px;
}

.complete-actions {
  display: flex;
  gap: 16px;
}

/* 复习容器 */
.review-container {
  width: 100%;
  max-width: 600px;
}

/* 进度条 */
.progress-bar {
  margin-bottom: 30px;
}

.progress-info {
  display: flex;
  justify-content: space-between;
  margin-bottom: 8px;
  font-size: 14px;
  color: #606266;
}

.accuracy {
  color: #67c23a;
  font-weight: 500;
}

/* 单词卡片 */
.word-card-container {
  perspective: 1000px;
  margin-bottom: 30px;
}

.word-card {
  position: relative;
  width: 100%;
  height: 350px;
  cursor: pointer;
  transform-style: preserve-3d;
  transition: transform 0.6s;
}

.word-card.flipped {
  transform: rotateY(180deg);
}

.card-front,
.card-back {
  position: absolute;
  width: 100%;
  height: 100%;
  backface-visibility: hidden;
  border-radius: 20px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 30px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.1);
}

.card-front {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.card-back {
  background: white;
  transform: rotateY(180deg);
  border: 1px solid #e4e7ed;
}

.word-text {
  font-size: 42px;
  font-weight: 700;
  margin-bottom: 12px;
}

.card-back .word-text {
  font-size: 32px;
  color: #303133;
}

.word-phonetic {
  display: flex;
  align-items: center;
  gap: 12px;
  font-size: 18px;
  opacity: 0.9;
}

.card-back .word-phonetic {
  color: #909399;
  font-size: 16px;
}

.hint-text {
  position: absolute;
  bottom: 30px;
  font-size: 14px;
  opacity: 0.7;
}

.divider {
  width: 60px;
  height: 3px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 2px;
  margin: 20px 0;
}

.meaning-cn {
  font-size: 24px;
  color: #303133;
  font-weight: 500;
  text-align: center;
  margin-bottom: 8px;
}

.meaning-en {
  font-size: 14px;
  color: #909399;
  text-align: center;
  font-style: italic;
  margin-bottom: 16px;
}

.example {
  background: #f5f7fa;
  padding: 12px 16px;
  border-radius: 8px;
  width: 100%;
  margin-top: 10px;
}

.example-en {
  font-size: 14px;
  color: #303133;
  margin: 0 0 4px 0;
}

.example-cn {
  font-size: 13px;
  color: #909399;
  margin: 0;
}

/* 操作按钮 */
.action-buttons {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 12px;
}

.action-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 16px 12px;
  height: auto;
  border-radius: 12px;
  transition: all 0.3s;
}

.action-btn:hover {
  transform: translateY(-2px);
}

.btn-icon {
  font-size: 24px;
  margin-bottom: 6px;
}

.btn-text {
  font-size: 14px;
  font-weight: 600;
  margin-bottom: 4px;
}

.btn-hint {
  font-size: 11px;
  opacity: 0.7;
}

.wrong-btn {
  background: #fef0f0;
  border-color: #fbc4c4;
  color: #f56c6c;
}

.wrong-btn:hover {
  background: #f56c6c;
  color: white;
}

.vague-btn {
  background: #fdf6ec;
  border-color: #f5dab1;
  color: #e6a23c;
}

.vague-btn:hover {
  background: #e6a23c;
  color: white;
}

.correct-btn {
  background: #f0f9eb;
  border-color: #c2e7b0;
  color: #67c23a;
}

.correct-btn:hover {
  background: #67c23a;
  color: white;
}

.easy-btn {
  background: #ecf5ff;
  border-color: #b3d8ff;
  color: #409eff;
}

.easy-btn:hover {
  background: #409eff;
  color: white;
}

.flip-hint {
  display: flex;
  justify-content: center;
}

.flip-hint .el-button {
  padding: 16px 60px;
  font-size: 16px;
}
</style>
