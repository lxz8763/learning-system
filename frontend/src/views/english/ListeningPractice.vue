<template>
  <div class="listening-practice">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2>🎧 听力学习</h2>
      <p class="subtitle">提升英语听力理解能力</p>
    </div>

    <!-- 练习模式选择 -->
    <div class="mode-selector">
      <div 
        v-for="mode in practiceModes" 
        :key="mode.id"
        class="mode-card"
        :class="{ active: currentMode === mode.id }"
        @click="selectMode(mode.id)"
      >
        <span class="mode-icon">{{ mode.icon }}</span>
        <div class="mode-info">
          <h4>{{ mode.name }}</h4>
          <p>{{ mode.description }}</p>
        </div>
      </div>
    </div>

    <!-- 难度和分类选择 -->
    <div class="filter-section">
      <div class="filter-item">
        <span class="filter-label">难度等级：</span>
        <el-radio-group v-model="difficulty" size="default" @change="fetchMaterials">
          <el-radio-button label="">全部</el-radio-button>
          <el-radio-button label="easy">初级</el-radio-button>
          <el-radio-button label="medium">中级</el-radio-button>
          <el-radio-button label="hard">高级</el-radio-button>
        </el-radio-group>
      </div>
      <div class="filter-item">
        <span class="filter-label">分类：</span>
        <el-select v-model="category" placeholder="全部分类" clearable @change="fetchMaterials">
          <el-option label="日常对话" value="daily" />
          <el-option label="商务英语" value="business" />
          <el-option label="学术英语" value="academic" />
          <el-option label="新闻播报" value="news" />
        </el-select>
      </div>
    </div>

    <!-- 听力材料列表 -->
    <div class="materials-section" v-if="!currentPractice" v-loading="loading">
      <h3>📚 听力材料</h3>
      <div class="materials-grid">
        <div 
          v-for="material in materials" 
          :key="material.id"
          class="material-card"
          @click="startPractice(material)"
        >
          <div class="material-cover" :class="material.category">
            <span class="cover-icon">{{ getCategoryIcon(material.category) }}</span>
          </div>
          <div class="material-info">
            <h4>{{ material.title }}</h4>
            <p class="material-desc">{{ material.description }}</p>
            <div class="material-meta">
              <el-tag size="small" :type="getDifficultyType(material.difficulty)">
                {{ getDifficultyLabel(material.difficulty) }}
              </el-tag>
              <span class="duration">
                <el-icon><Timer /></el-icon>
                {{ formatDuration(material.duration) }}
              </span>
            </div>
          </div>
        </div>
      </div>
      <el-empty v-if="materials.length === 0 && !loading" description="暂无听力材料" />
    </div>

    <!-- 练习界面 -->
    <div class="practice-area" v-if="currentPractice">
      <div class="practice-header">
        <el-button @click="exitPractice" text>
          <el-icon><ArrowLeft /></el-icon>
          返回列表
        </el-button>
        <h3>{{ currentPractice.title }}</h3>
        <el-tag :type="getDifficultyType(currentPractice.difficulty)">
          {{ getDifficultyLabel(currentPractice.difficulty) }}
        </el-tag>
      </div>

      <!-- 文本显示区域（带TTS） -->
      <div class="audio-section">
        <div class="text-display" v-if="showText">
          <div class="original-text">
            <h4>原文</h4>
            <p>{{ currentPractice.audio_text }}</p>
          </div>
          <div class="translation-text" v-if="showTranslation">
            <h4>译文</h4>
            <p>{{ currentPractice.audio_translation }}</p>
          </div>
        </div>
        
        <div class="audio-controls">
          <el-button-group>
            <el-button @click="speakText" :loading="isSpeaking">
              <el-icon><VideoPlay /></el-icon>
              播放原文
            </el-button>
            <el-button @click="stopSpeak" v-if="isSpeaking">
              <el-icon><VideoPause /></el-icon>
              停止
            </el-button>
          </el-button-group>
          
          <el-button-group class="ml-4">
            <el-button @click.stop="toggleShowText">
              {{ showText ? '隐藏原文' : '显示原文' }}
            </el-button>
            <el-button @click.stop="toggleShowTranslation">
              {{ showTranslation ? '隐藏译文' : '显示译文' }}
            </el-button>
          </el-button-group>
          
          <div class="play-info">
            已播放：{{ playCount }} 次
          </div>
        </div>
      </div>

      <!-- 听写练习 -->
      <div class="exercise-area" v-if="currentMode === 'dictation'">
        <h4>📝 听写练习</h4>
        <p class="hint">请先隐藏原文，听音频后写出内容</p>
        <el-input
          v-model="dictationText"
          type="textarea"
          :rows="6"
          placeholder="请在此输入听到的内容..."
        />
        <div class="action-buttons">
          <el-button type="primary" @click="checkDictation">检查答案</el-button>
          <el-button @click="showText = true">显示原文</el-button>
        </div>
      </div>

      <!-- 选择题练习 -->
      <div class="exercise-area" v-else-if="currentMode === 'choice' && exercises.questions">
        <h4>📋 选择题</h4>
        <div class="question-list">
          <div 
            v-for="(question, index) in exercises.questions" 
            :key="index"
            class="question-item"
            :class="{ 
              correct: showResult && answers[index] === question.answer,
              wrong: showResult && answers[index] !== undefined && answers[index] !== question.answer
            }"
          >
            <p class="question-text">{{ index + 1 }}. {{ question.question }}</p>
            <el-radio-group v-model="answers[index]" :disabled="showResult">
              <el-radio 
                v-for="(option, oIndex) in question.options" 
                :key="oIndex"
                :label="oIndex"
                class="option-item"
              >
                {{ String.fromCharCode(65 + oIndex) }}. {{ option }}
              </el-radio>
            </el-radio-group>
            <div v-if="showResult && answers[index] !== question.answer" class="correct-answer">
              正确答案：{{ String.fromCharCode(65 + question.answer) }}
            </div>
          </div>
        </div>
        <div class="action-buttons">
          <el-button type="primary" @click="submitAnswers" :disabled="showResult">提交答案</el-button>
          <el-button @click="retryPractice" v-if="showResult">重新练习</el-button>
        </div>
      </div>

      <!-- 填空练习 -->
      <div class="exercise-area" v-else-if="currentMode === 'fill' && exercises.blanks">
        <h4>✏️ 填空练习</h4>
        <p class="hint">根据听到的内容，填写句子中的空白处</p>
        <div class="fill-sentences">
          <div 
            v-for="(blank, index) in exercises.blanks" 
            :key="index"
            class="fill-item"
            :class="{ 
              correct: showResult && fillAnswers[index]?.toLowerCase() === blank.answer.toLowerCase(),
              wrong: showResult && fillAnswers[index] && fillAnswers[index]?.toLowerCase() !== blank.answer.toLowerCase()
            }"
          >
            <span>{{ index + 1 }}. {{ blank.context.replace('___', '') }}</span>
            <el-input 
              v-model="fillAnswers[index]"
              class="fill-input"
              style="width: 120px;"
              placeholder="填空"
              :disabled="showResult"
            />
            <span v-if="showResult && fillAnswers[index]?.toLowerCase() !== blank.answer.toLowerCase()" class="correct-answer">
              (正确答案: {{ blank.answer }})
            </span>
          </div>
        </div>
        <div class="action-buttons">
          <el-button type="primary" @click="checkFillAnswers" :disabled="showResult">检查答案</el-button>
          <el-button @click="retryPractice" v-if="showResult">重新练习</el-button>
        </div>
      </div>

      <!-- 无练习数据提示 -->
      <div class="exercise-area" v-else>
        <el-empty description="该材料暂无此类型练习" />
      </div>

      <!-- 结果展示 -->
      <div class="result-panel" v-if="showResult">
        <div class="result-header" :class="resultClass">
          <span class="result-icon">{{ resultIcon }}</span>
          <h3>{{ resultTitle }}</h3>
        </div>
        <div class="result-stats">
          <div class="stat-item">
            <span class="stat-value">{{ correctCount }}</span>
            <span class="stat-label">正确</span>
          </div>
          <div class="stat-item">
            <span class="stat-value">{{ wrongCount }}</span>
            <span class="stat-label">错误</span>
          </div>
          <div class="stat-item">
            <span class="stat-value">{{ accuracy }}%</span>
            <span class="stat-label">正确率</span>
          </div>
        </div>
        <div class="result-actions">
          <el-button @click="retryPractice">重新练习</el-button>
          <el-button type="primary" @click="nextPractice">下一篇</el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import { Timer, ArrowLeft, VideoPlay, VideoPause } from '@element-plus/icons-vue'
import { getListeningMaterials, savePracticeRecord } from '@/api/english'

// 练习模式
const practiceModes = [
  { id: 'dictation', name: '听写练习', icon: '📝', description: '听音频写出完整内容' },
  { id: 'choice', name: '选择题', icon: '📋', description: '根据音频选择正确答案' },
  { id: 'fill', name: '填空练习', icon: '✏️', description: '填写句子中的空白处' }
]

const currentMode = ref('choice')
const difficulty = ref('')
const category = ref('')
const loading = ref(false)
const currentPractice = ref(null)

// 音频相关
const isSpeaking = ref(false)
const playCount = ref(0)
const showText = ref(false)
const showTranslation = ref(false)

// 答题相关
const dictationText = ref('')
const answers = ref({})
const fillAnswers = ref({})
const showResult = ref(false)
const correctCount = ref(0)
const wrongCount = ref(0)

// 材料列表
const materials = ref([])

// 获取练习数据
const exercises = computed(() => {
  if (!currentPractice.value?.exercises) return {}
  try {
    return typeof currentPractice.value.exercises === 'string' 
      ? JSON.parse(currentPractice.value.exercises) 
      : currentPractice.value.exercises
  } catch {
    return {}
  }
})

// 获取材料列表
const fetchMaterials = async () => {
  loading.value = true
  try {
    const params = {}
    if (difficulty.value) params.difficulty = difficulty.value
    if (category.value) params.category = category.value
    
    const data = await getListeningMaterials(params)
    materials.value = data
  } catch (error) {
    console.error('获取听力材料失败:', error)
    ElMessage.error('获取听力材料失败')
  } finally {
    loading.value = false
  }
}

// 方法
const selectMode = (mode) => {
  currentMode.value = mode
}

const getCategoryIcon = (cat) => {
  const icons = {
    daily: '💬',
    business: '💼',
    academic: '🎓',
    news: '📰'
  }
  return icons[cat] || '🎧'
}

const getDifficultyType = (diff) => {
  const types = { easy: 'success', medium: 'warning', hard: 'danger' }
  return types[diff] || 'info'
}

const getDifficultyLabel = (diff) => {
  const labels = { easy: '初级', medium: '中级', hard: '高级' }
  return labels[diff] || diff
}

const formatDuration = (seconds) => {
  if (!seconds) return '0:00'
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${mins}:${secs.toString().padStart(2, '0')}`
}

const startPractice = (material) => {
  currentPractice.value = material
  answers.value = {}
  fillAnswers.value = {}
  dictationText.value = ''
  showResult.value = false
  playCount.value = 0
  showText.value = false
  showTranslation.value = false
}

const exitPractice = () => {
  currentPractice.value = null
  showResult.value = false
  stopSpeak()
}

// TTS 语音合成
let speechSynthesis = window.speechSynthesis
let utterance = null

const speakText = () => {
  if (!currentPractice.value?.audio_text) return
  
  stopSpeak()
  
  utterance = new SpeechSynthesisUtterance(currentPractice.value.audio_text)
  utterance.lang = 'en-US'
  utterance.rate = 0.9
  
  utterance.onstart = () => {
    isSpeaking.value = true
  }
  
  utterance.onend = () => {
    isSpeaking.value = false
    playCount.value++
  }
  
  utterance.onerror = () => {
    isSpeaking.value = false
    ElMessage.error('语音播放失败')
  }
  
  speechSynthesis.speak(utterance)
}

const stopSpeak = () => {
  if (speechSynthesis) {
    speechSynthesis.cancel()
  }
  isSpeaking.value = false
}

// 检查听写
const checkDictation = () => {
  const original = currentPractice.value.audio_text.toLowerCase().replace(/[.,!?]/g, '')
  const input = dictationText.value.toLowerCase().replace(/[.,!?]/g, '')
  
  const similarity = calculateSimilarity(original, input)
  correctCount.value = Math.round(similarity * 100)
  wrongCount.value = 100 - correctCount.value
  showResult.value = true
  
  // 保存练习记录
  savePracticeRecord({
    practice_type: 'listening',
    material_id: currentPractice.value.id,
    score: correctCount.value,
    duration: playCount.value * 60
  }).catch(console.error)
}

const calculateSimilarity = (str1, str2) => {
  const words1 = str1.split(/\s+/)
  const words2 = str2.split(/\s+/)
  let matches = 0
  
  words2.forEach(word => {
    if (words1.includes(word)) matches++
  })
  
  return matches / Math.max(words1.length, 1)
}

// 提交选择题答案
const submitAnswers = () => {
  if (!exercises.value.questions) return
  
  let correct = 0
  let wrong = 0
  
  exercises.value.questions.forEach((q, index) => {
    if (answers.value[index] === q.answer) {
      correct++
    } else {
      wrong++
    }
  })
  
  correctCount.value = correct
  wrongCount.value = wrong
  showResult.value = true
  
  // 保存练习记录
  savePracticeRecord({
    practice_type: 'listening',
    material_id: currentPractice.value.id,
    score: Math.round((correct / (correct + wrong)) * 100),
    duration: playCount.value * 60
  }).catch(console.error)
}

// 检查填空答案
const checkFillAnswers = () => {
  if (!exercises.value.blanks) return
  
  let correct = 0
  let wrong = 0
  
  exercises.value.blanks.forEach((blank, index) => {
    const userAnswer = fillAnswers.value[index] || ''
    if (userAnswer.toLowerCase().trim() === blank.answer.toLowerCase()) {
      correct++
    } else {
      wrong++
    }
  })
  
  correctCount.value = correct
  wrongCount.value = wrong
  showResult.value = true
  
  // 保存练习记录
  savePracticeRecord({
    practice_type: 'listening',
    material_id: currentPractice.value.id,
    score: Math.round((correct / (correct + wrong)) * 100),
    duration: playCount.value * 60
  }).catch(console.error)
}

const accuracy = computed(() => {
  const total = correctCount.value + wrongCount.value
  if (total === 0) return 0
  return Math.round((correctCount.value / total) * 100)
})

const resultClass = computed(() => {
  if (accuracy.value >= 80) return 'excellent'
  if (accuracy.value >= 60) return 'good'
  return 'needs-work'
})

const resultIcon = computed(() => {
  if (accuracy.value >= 80) return '🎉'
  if (accuracy.value >= 60) return '👍'
  return '💪'
})

const resultTitle = computed(() => {
  if (accuracy.value >= 80) return '太棒了！'
  if (accuracy.value >= 60) return '不错哦！'
  return '继续加油！'
})

const toggleShowText = () => {
  showText.value = !showText.value
}

const toggleShowTranslation = () => {
  showTranslation.value = !showTranslation.value
}

const retryPractice = () => {
  answers.value = {}
  fillAnswers.value = {}
  dictationText.value = ''
  showResult.value = false
}

const nextPractice = () => {
  const currentIndex = materials.value.findIndex(m => m.id === currentPractice.value.id)
  const nextIndex = (currentIndex + 1) % materials.value.length
  if (materials.value[nextIndex]) {
    startPractice(materials.value[nextIndex])
  }
}

onMounted(() => {
  fetchMaterials()
})

onUnmounted(() => {
  stopSpeak()
})
</script>

<style scoped>
.listening-practice {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 30px;
}

.page-header h2 {
  margin: 0 0 8px;
  font-size: 24px;
  color: #333;
}

.subtitle {
  color: #666;
  margin: 0;
}

.mode-selector {
  display: flex;
  gap: 16px;
  margin-bottom: 24px;
}

.mode-card {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px;
  background: #fff;
  border-radius: 12px;
  border: 2px solid #e0e0e0;
  cursor: pointer;
  transition: all 0.3s;
}

.mode-card:hover {
  border-color: #667eea;
}

.mode-card.active {
  border-color: #667eea;
  background: linear-gradient(135deg, #667eea10, #764ba210);
}

.mode-icon {
  font-size: 32px;
}

.mode-info h4 {
  margin: 0 0 4px;
  font-size: 16px;
  color: #333;
}

.mode-info p {
  margin: 0;
  font-size: 12px;
  color: #999;
}

.filter-section {
  display: flex;
  align-items: center;
  gap: 24px;
  margin-bottom: 24px;
  flex-wrap: wrap;
  background: #fff;
  padding: 16px 20px;
  border-radius: 12px;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}

.filter-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.filter-item:last-child {
  min-width: 260px;
}

.filter-item :deep(.el-select) {
  min-width: 180px;
}

.filter-label {
  font-weight: 500;
  color: #333;
  white-space: nowrap;
}

.materials-section h3 {
  margin: 0 0 16px;
  font-size: 18px;
  color: #333;
}

.materials-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.material-card {
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
  cursor: pointer;
  transition: transform 0.3s, box-shadow 0.3s;
  box-shadow: 0 2px 8px rgba(0,0,0,0.06);
}

.material-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.12);
}

.material-cover {
  height: 120px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  display: flex;
  align-items: center;
  justify-content: center;
}

.material-cover.daily {
  background: linear-gradient(135deg, #11998e, #38ef7d);
}

.material-cover.business {
  background: linear-gradient(135deg, #667eea, #764ba2);
}

.material-cover.academic {
  background: linear-gradient(135deg, #f093fb, #f5576c);
}

.material-cover.news {
  background: linear-gradient(135deg, #4facfe, #00f2fe);
}

.cover-icon {
  font-size: 48px;
}

.material-info {
  padding: 16px;
}

.material-info h4 {
  margin: 0 0 8px;
  font-size: 16px;
  color: #333;
}

.material-desc {
  margin: 0 0 12px;
  font-size: 13px;
  color: #666;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.material-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.duration {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  color: #999;
}

.practice-area {
  background: #fff;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}

.practice-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #f0f0f0;
}

.practice-header h3 {
  margin: 0;
  font-size: 18px;
  color: #333;
  flex: 1;
}

.audio-section {
  background: #f8f9fa;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 24px;
}

.text-display {
  margin-bottom: 16px;
  padding: 16px;
  background: #fff;
  border-radius: 8px;
}

.text-display h4 {
  margin: 0 0 8px;
  font-size: 14px;
  color: #667eea;
}

.text-display p {
  margin: 0;
  line-height: 1.8;
  color: #333;
}

.original-text {
  margin-bottom: 16px;
}

.translation-text {
  padding-top: 16px;
  border-top: 1px dashed #e0e0e0;
}

.translation-text h4 {
  color: #e6a23c;
}

.audio-controls {
  display: flex;
  align-items: center;
  gap: 16px;
  flex-wrap: wrap;
}

.ml-4 {
  margin-left: 16px;
}

.play-info {
  margin-left: auto;
  font-size: 14px;
  color: #999;
}

.exercise-area {
  margin-top: 24px;
}

.exercise-area h4 {
  margin: 0 0 8px;
  font-size: 16px;
  color: #333;
}

.hint {
  color: #666;
  font-size: 14px;
  margin-bottom: 16px;
}

.question-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.question-item {
  padding: 16px;
  background: #f8f9fa;
  border-radius: 8px;
  border-left: 3px solid transparent;
}

.question-item.correct {
  background: #f0f9eb;
  border-left-color: #67c23a;
}

.question-item.wrong {
  background: #fef0f0;
  border-left-color: #f56c6c;
}

.question-text {
  margin: 0 0 12px;
  font-weight: 500;
  color: #333;
}

.option-item {
  display: block;
  margin: 8px 0;
}

.correct-answer {
  margin-top: 8px;
  color: #67c23a;
  font-size: 13px;
}

.fill-sentences {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.fill-item {
  padding: 12px;
  background: #f8f9fa;
  border-radius: 8px;
  line-height: 2;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
  border-left: 3px solid transparent;
}

.fill-item.correct {
  background: #f0f9eb;
  border-left-color: #67c23a;
}

.fill-item.wrong {
  background: #fef0f0;
  border-left-color: #f56c6c;
}

.fill-input {
  display: inline-block;
}

.fill-input :deep(.el-input__wrapper) {
  border-bottom: 2px solid #667eea;
  border-radius: 0;
  box-shadow: none;
  background: transparent;
}

.action-buttons {
  margin-top: 20px;
  display: flex;
  gap: 12px;
}

.result-panel {
  margin-top: 24px;
  padding: 24px;
  background: #f8f9fa;
  border-radius: 12px;
  text-align: center;
}

.result-header {
  margin-bottom: 20px;
}

.result-header.excellent { color: #67c23a; }
.result-header.good { color: #e6a23c; }
.result-header.needs-work { color: #f56c6c; }

.result-icon {
  font-size: 48px;
  display: block;
  margin-bottom: 8px;
}

.result-header h3 {
  margin: 0;
  font-size: 24px;
}

.result-stats {
  display: flex;
  justify-content: center;
  gap: 40px;
  margin-bottom: 20px;
}

.stat-item {
  text-align: center;
}

.stat-value {
  display: block;
  font-size: 32px;
  font-weight: 600;
  color: #333;
}

.stat-label {
  font-size: 14px;
  color: #999;
}

.result-actions {
  display: flex;
  justify-content: center;
  gap: 12px;
}
</style>
