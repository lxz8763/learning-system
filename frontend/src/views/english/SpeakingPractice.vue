<template>
  <div class="speaking-practice">
    <!-- 页面头部 -->
    <div class="page-header">
      <h1>🎤 口语学习</h1>
      <p class="subtitle">提升英语口语表达能力，纠正发音</p>
    </div>

    <!-- 练习模式选择 -->
    <div class="mode-selection">
      <div 
        v-for="mode in practiceModes" 
        :key="mode.key"
        class="mode-card"
        :class="{ active: currentMode === mode.key }"
        @click="selectMode(mode.key)"
      >
        <div class="mode-icon" :style="{ background: mode.gradient }">
          <span>{{ mode.emoji }}</span>
        </div>
        <div class="mode-info">
          <h3>{{ mode.name }}</h3>
          <p>{{ mode.description }}</p>
        </div>
      </div>
    </div>

    <div class="main-content">
      <!-- 跟读练习 -->
      <div v-if="currentMode === 'shadow'" class="shadow-practice" v-loading="loading">
        <div class="practice-header">
          <el-select v-model="shadowSettings.difficulty" placeholder="难度" @change="fetchSentences">
            <el-option label="初级" value="easy" />
            <el-option label="中级" value="medium" />
            <el-option label="高级" value="hard" />
          </el-select>
          <el-select v-model="shadowSettings.category" placeholder="类型" @change="fetchSentences">
            <el-option label="日常对话" value="daily" />
            <el-option label="商务英语" value="business" />
            <el-option label="学术英语" value="academic" />
          </el-select>
        </div>

        <div class="sentence-card" v-if="sentences.length > 0">
          <div class="sentence-number">
            第 {{ currentSentenceIndex + 1 }} / {{ sentences.length }} 句
          </div>
          <div class="sentence-content">
            <p class="english">{{ currentSentence.english }}</p>
            <p class="chinese" v-if="showTranslation">{{ currentSentence.chinese }}</p>
          </div>
          <div class="sentence-actions">
            <el-button-group>
              <el-tooltip content="播放原音">
                <el-button @click="speakSentence" :loading="isSpeaking">
                  <el-icon><VideoPlay /></el-icon>
                </el-button>
              </el-tooltip>
              <el-tooltip content="显示/隐藏翻译">
                <el-button @click="showTranslation = !showTranslation" :type="showTranslation ? 'primary' : 'default'">
                  <el-icon><View /></el-icon>
                </el-button>
              </el-tooltip>
              <el-tooltip content="上一句">
                <el-button @click="prevSentence" :disabled="currentSentenceIndex === 0">
                  <el-icon><ArrowLeft /></el-icon>
                </el-button>
              </el-tooltip>
              <el-tooltip content="下一句">
                <el-button @click="nextSentence" :disabled="currentSentenceIndex === sentences.length - 1">
                  <el-icon><ArrowRight /></el-icon>
                </el-button>
              </el-tooltip>
            </el-button-group>
          </div>
        </div>

        <el-empty v-else-if="!loading" description="暂无跟读句子" />

        <!-- AI评分录音区域 -->
        <div class="ai-assessment-section" v-if="sentences.length > 0">
          <div class="assessment-header">
            <h4>🎤 AI发音评分</h4>
            <el-tag type="info" size="small">点击录音按钮开始</el-tag>
          </div>
          
          <div class="recording-controls">
            <el-button 
              :type="isRecording ? 'danger' : 'primary'" 
              size="large"
              circle
              @click="toggleRecording"
              :loading="isAssessing"
            >
              <el-icon v-if="!isRecording && !isAssessing"><Microphone /></el-icon>
              <span v-else-if="isRecording">●</span>
            </el-button>
            <span class="recording-status">
              {{ isRecording ? '录音中...' : (isAssessing ? '评分中...' : '点击开始录音') }}
            </span>
          </div>

          <!-- 评分结果展示 -->
          <div class="assessment-result" v-if="assessmentResult">
            <div class="score-overview">
              <div class="main-score" :class="getScoreClass(assessmentResult.overall_score)">
                <span class="score-value">{{ assessmentResult.overall_score }}</span>
                <span class="score-label">综合评分</span>
              </div>
              <div class="score-details">
                <div class="score-item">
                  <span class="item-label">发音</span>
                  <el-progress 
                    :percentage="assessmentResult.pronunciation_score" 
                    :stroke-width="8"
                    :color="getProgressColor(assessmentResult.pronunciation_score)"
                  />
                </div>
                <div class="score-item">
                  <span class="item-label">流利度</span>
                  <el-progress 
                    :percentage="assessmentResult.fluency_score" 
                    :stroke-width="8"
                    :color="getProgressColor(assessmentResult.fluency_score)"
                  />
                </div>
                <div class="score-item">
                  <span class="item-label">完整度</span>
                  <el-progress 
                    :percentage="assessmentResult.completeness_score" 
                    :stroke-width="8"
                    :color="getProgressColor(assessmentResult.completeness_score)"
                  />
                </div>
                <div class="score-item">
                  <span class="item-label">准确度</span>
                  <el-progress 
                    :percentage="assessmentResult.accuracy_score" 
                    :stroke-width="8"
                    :color="getProgressColor(assessmentResult.accuracy_score)"
                  />
                </div>
              </div>
            </div>

            <div class="feedback-section">
              <p class="feedback-text">{{ assessmentResult.feedback }}</p>
            </div>

            <!-- 单词评分详情 -->
            <div class="word-scores" v-if="assessmentResult.word_scores?.length">
              <h5>单词评分详情</h5>
              <div class="word-score-list">
                <span 
                  v-for="(ws, idx) in assessmentResult.word_scores" 
                  :key="idx"
                  class="word-score-item"
                  :class="ws.status"
                >
                  {{ ws.word }}
                  <small>({{ ws.score }})</small>
                </span>
              </div>
            </div>

            <!-- 改进建议 -->
            <div class="suggestions" v-if="assessmentResult.suggestions?.length">
              <h5>改进建议</h5>
              <ul>
                <li v-for="(suggestion, idx) in assessmentResult.suggestions" :key="idx">
                  {{ suggestion }}
                </li>
              </ul>
            </div>

            <el-button type="primary" @click="retryAssessment" style="margin-top: 16px;">
              🔄 重新录音
            </el-button>
          </div>
        </div>
      </div>

      <!-- 情景对话 -->
      <div v-else-if="currentMode === 'scenario'" class="scenario-practice" v-loading="loading">
        <div class="scenario-list" v-if="!currentScenario">
          <h3>🎭 选择对话场景</h3>
          <div class="scenario-grid">
            <div 
              v-for="scenario in scenarios" 
              :key="scenario.id"
              class="scenario-card"
              @click="startScenario(scenario)"
            >
              <div class="scenario-emoji">{{ scenario.emoji || '💬' }}</div>
              <div class="scenario-info">
                <h4>{{ scenario.name }}</h4>
                <p>{{ scenario.description }}</p>
                <div class="scenario-meta">
                  <el-tag size="small" :type="getDifficultyType(scenario.difficulty)">
                    {{ getDifficultyLabel(scenario.difficulty) }}
                  </el-tag>
                  <span class="category">{{ getCategoryLabel(scenario.category) }}</span>
                </div>
              </div>
            </div>
          </div>
          <el-empty v-if="scenarios.length === 0 && !loading" description="暂无对话场景" />
        </div>

        <div class="scenario-dialogue" v-else>
          <div class="dialogue-header">
            <el-button @click="currentScenario = null" text>
              <el-icon><ArrowLeft /></el-icon>
              返回场景列表
            </el-button>
            <h3>{{ currentScenario.name }}</h3>
          </div>

          <div class="role-info">
            <div class="role user-role">
              <span class="role-label">你的角色</span>
              <span class="role-name">{{ currentScenario.user_role }}</span>
            </div>
            <div class="role ai-role">
              <span class="role-label">AI角色</span>
              <span class="role-name">{{ currentScenario.ai_role }}</span>
            </div>
          </div>

          <div class="dialogue-content">
            <div 
              v-for="(line, index) in dialogueLines" 
              :key="index"
              class="dialogue-line"
              :class="{ 'user-line': line.role === 'user', 'ai-line': line.role === 'ai' }"
            >
              <div class="line-avatar">
                {{ line.role === 'user' ? '👤' : '🤖' }}
              </div>
              <div class="line-content">
                <p class="line-text">{{ line.text }}</p>
                <el-button 
                  size="small" 
                  @click="speakLine(line.text)"
                  :loading="speakingLine === index"
                >
                  <el-icon><VideoPlay /></el-icon>
                  播放
                </el-button>
              </div>
            </div>
          </div>

          <div class="dialogue-actions">
            <el-button type="primary" @click="practiceDialogue">
              开始对话练习
            </el-button>
          </div>
        </div>
      </div>

      <!-- 自由对话 -->
      <div v-else-if="currentMode === 'free'" class="free-practice">
        <div class="free-chat">
          <div class="chat-messages" ref="chatContainer">
            <div 
              v-for="(msg, index) in chatMessages" 
              :key="index"
              class="chat-message"
              :class="{ 'user-message': msg.role === 'user', 'ai-message': msg.role === 'ai' }"
            >
              <div class="message-avatar">
                {{ msg.role === 'user' ? '👤' : '🤖' }}
              </div>
              <div class="message-content">
                <p>{{ msg.text }}</p>
                <el-button 
                  v-if="msg.role === 'ai'"
                  size="small" 
                  text
                  @click="speakLine(msg.text)"
                >
                  <el-icon><VideoPlay /></el-icon>
                </el-button>
              </div>
            </div>
            <div v-if="chatMessages.length === 0" class="chat-empty">
              <p>👋 Hi! I'm your English practice partner.</p>
              <p>Feel free to start a conversation with me!</p>
              <p class="hint">你可以用英语和我聊天，我会帮你纠正表达</p>
            </div>
          </div>

          <div class="chat-input">
            <el-input 
              v-model="userInput"
              placeholder="输入英语消息..."
              @keyup.enter="sendMessage"
            >
              <template #append>
                <el-button @click="sendMessage" :loading="sending">
                  发送
                </el-button>
              </template>
            </el-input>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick, onUnmounted } from 'vue'
import { ElMessage } from 'element-plus'
import { VideoPlay, View, ArrowLeft, ArrowRight, Microphone } from '@element-plus/icons-vue'
import { getSpeakingScenarios, getSpeakingSentences, savePracticeRecord, assessSpeech } from '@/api/english'

// 练习模式
const practiceModes = [
  { 
    key: 'shadow', 
    name: '跟读练习', 
    emoji: '🎧',
    description: '听标准发音后跟读，提升语感',
    gradient: 'linear-gradient(135deg, #667eea, #764ba2)'
  },
  { 
    key: 'scenario', 
    name: '情景对话', 
    emoji: '🎭',
    description: '真实场景模拟对话练习',
    gradient: 'linear-gradient(135deg, #f093fb, #f5576c)'
  },
  { 
    key: 'free', 
    name: '自由对话', 
    emoji: '💬',
    description: 'AI陪练，自由英语交流',
    gradient: 'linear-gradient(135deg, #4facfe, #00f2fe)'
  }
]

const currentMode = ref('shadow')
const loading = ref(false)

// 跟读练习
const shadowSettings = ref({
  difficulty: 'easy',
  category: 'daily'
})
const sentences = ref([])
const currentSentenceIndex = ref(0)
const showTranslation = ref(false)
const isSpeaking = ref(false)

const currentSentence = computed(() => {
  return sentences.value[currentSentenceIndex.value] || { english: '', chinese: '' }
})

// AI语音评分相关
const isRecording = ref(false)
const isAssessing = ref(false)
const assessmentResult = ref(null)
let recognition = null
let recognizedText = ''

// 情景对话
const scenarios = ref([])
const currentScenario = ref(null)
const speakingLine = ref(-1)

const dialogueLines = computed(() => {
  if (!currentScenario.value?.dialogue_script) return []
  try {
    return typeof currentScenario.value.dialogue_script === 'string'
      ? JSON.parse(currentScenario.value.dialogue_script)
      : currentScenario.value.dialogue_script
  } catch {
    return []
  }
})

// 自由对话
const chatMessages = ref([])
const userInput = ref('')
const sending = ref(false)
const chatContainer = ref(null)

// 方法
const selectMode = (mode) => {
  currentMode.value = mode
  if (mode === 'shadow') {
    fetchSentences()
  } else if (mode === 'scenario') {
    fetchScenarios()
  }
}

const getDifficultyType = (diff) => {
  const types = { easy: 'success', medium: 'warning', hard: 'danger' }
  return types[diff] || 'info'
}

const getDifficultyLabel = (diff) => {
  const labels = { easy: '初级', medium: '中级', hard: '高级' }
  return labels[diff] || diff
}

const getCategoryLabel = (cat) => {
  const labels = {
    daily: '日常对话',
    business: '商务英语',
    academic: '学术英语',
    travel: '旅行英语'
  }
  return labels[cat] || cat
}

// 获取跟读句子
const fetchSentences = async () => {
  loading.value = true
  assessmentResult.value = null  // 切换时清除评分结果
  try {
    const params = {
      difficulty: shadowSettings.value.difficulty,
      category: shadowSettings.value.category
    }
    const data = await getSpeakingSentences(params)
    sentences.value = data
    currentSentenceIndex.value = 0
  } catch (error) {
    console.error('获取跟读句子失败:', error)
    ElMessage.error('获取跟读句子失败')
  } finally {
    loading.value = false
  }
}

// ============ AI语音评分功能 ============

// 初始化语音识别
const initSpeechRecognition = () => {
  const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition
  if (!SpeechRecognition) {
    console.warn('浏览器不支持语音识别')
    return null
  }
  
  recognition = new SpeechRecognition()
  recognition.lang = 'en-US'
  recognition.continuous = false
  recognition.interimResults = true
  recognition.maxAlternatives = 1
  
  recognition.onresult = (event) => {
    const result = event.results[event.results.length - 1]
    if (result.isFinal) {
      recognizedText = result[0].transcript
      console.log('识别结果:', recognizedText)
    }
  }
  
  recognition.onerror = (event) => {
    console.error('语音识别错误:', event.error)
    isRecording.value = false
    if (event.error === 'no-speech') {
      ElMessage.warning('未检测到语音，请重试')
    } else if (event.error === 'not-allowed') {
      ElMessage.error('请允许使用麦克风')
    }
  }
  
  recognition.onend = () => {
    if (isRecording.value) {
      isRecording.value = false
      // 录音结束，开始评分
      performAssessment()
    }
  }
  
  return recognition
}

// 切换录音状态
const toggleRecording = () => {
  if (isRecording.value) {
    stopRecording()
  } else {
    startRecording()
  }
}

// 开始录音
const startRecording = () => {
  if (!currentSentence.value.english) {
    ElMessage.warning('请先选择一个句子')
    return
  }
  
  assessmentResult.value = null
  recognizedText = ''
  
  // 检查是否支持语音识别
  if (!recognition) {
    recognition = initSpeechRecognition()
  }
  
  if (recognition) {
    try {
      recognition.start()
      isRecording.value = true
      ElMessage.info('开始录音，请朗读句子...')
    } catch (error) {
      console.error('启动录音失败:', error)
      // 如果语音识别失败，使用模拟模式
      isRecording.value = true
      ElMessage.info('开始录音（模拟模式）...')
      setTimeout(() => {
        stopRecording()
      }, 3000)
    }
  } else {
    // 浏览器不支持语音识别，使用模拟模式
    isRecording.value = true
    ElMessage.info('开始录音（模拟模式）...')
    setTimeout(() => {
      stopRecording()
    }, 3000)
  }
}

// 停止录音
const stopRecording = () => {
  isRecording.value = false
  if (recognition) {
    try {
      recognition.stop()
    } catch (e) {
      // 忽略停止错误
    }
  }
  // 如果没有识别结果（模拟模式），直接调用评分
  if (!recognizedText) {
    performAssessment()
  }
}

// 执行AI评分
const performAssessment = async () => {
  isAssessing.value = true
  
  try {
    const result = await assessSpeech({
      text: currentSentence.value.english,
      user_text: recognizedText || undefined
    })
    
    assessmentResult.value = result
    
    // 保存练习记录
    await savePracticeRecord({
      practice_type: 'speaking',
      material_id: sentences.value[currentSentenceIndex.value]?.id || 0,
      score: Math.round(result.overall_score),
      duration: 5
    }).catch(console.error)
    
    ElMessage.success(`评分完成：${result.overall_score}分`)
  } catch (error) {
    console.error('评分失败:', error)
    ElMessage.error('评分失败，请重试')
  } finally {
    isAssessing.value = false
  }
}

// 重新录音
const retryAssessment = () => {
  assessmentResult.value = null
  recognizedText = ''
}

// 获取分数对应的样式类
const getScoreClass = (score) => {
  if (score >= 90) return 'excellent'
  if (score >= 80) return 'good'
  if (score >= 70) return 'fair'
  if (score >= 60) return 'pass'
  return 'poor'
}

// 获取进度条颜色
const getProgressColor = (score) => {
  if (score >= 90) return '#67c23a'
  if (score >= 80) return '#409eff'
  if (score >= 70) return '#e6a23c'
  if (score >= 60) return '#f56c6c'
  return '#909399'
}

// 获取情景列表
const fetchScenarios = async () => {
  loading.value = true
  try {
    const data = await getSpeakingScenarios()
    scenarios.value = data
  } catch (error) {
    console.error('获取情景列表失败:', error)
    ElMessage.error('获取情景列表失败')
  } finally {
    loading.value = false
  }
}

// TTS语音
let speechSynthesis = window.speechSynthesis
let utterance = null

const speakSentence = () => {
  if (!currentSentence.value.english) return
  speakText(currentSentence.value.english)
}

const speakLine = (text) => {
  speakText(text)
}

const speakText = (text) => {
  if (speechSynthesis) {
    speechSynthesis.cancel()
  }
  
  utterance = new SpeechSynthesisUtterance(text)
  utterance.lang = 'en-US'
  utterance.rate = 0.9
  
  utterance.onstart = () => {
    isSpeaking.value = true
  }
  
  utterance.onend = () => {
    isSpeaking.value = false
  }
  
  utterance.onerror = () => {
    isSpeaking.value = false
  }
  
  speechSynthesis.speak(utterance)
}

const prevSentence = () => {
  if (currentSentenceIndex.value > 0) {
    currentSentenceIndex.value--
  }
}

const nextSentence = () => {
  if (currentSentenceIndex.value < sentences.value.length - 1) {
    currentSentenceIndex.value++
  }
}

// 情景对话
const startScenario = (scenario) => {
  currentScenario.value = scenario
}

const practiceDialogue = () => {
  ElMessage.info('开始对话练习！请按照对话脚本进行练习')
  // 保存练习记录
  savePracticeRecord({
    practice_type: 'speaking',
    material_id: currentScenario.value.id,
    score: 80,
    duration: 0
  }).catch(console.error)
}

// 自由对话
const sendMessage = async () => {
  if (!userInput.value.trim()) return
  
  const message = userInput.value.trim()
  chatMessages.value.push({ role: 'user', text: message })
  userInput.value = ''
  
  await nextTick()
  scrollToBottom()
  
  sending.value = true
  try {
    // 调用AI对话API
    const response = await request({
      url: '/ai/chat',
      method: 'post',
      data: {
        message: `You are an English practice partner. Please respond in English to help the user practice. User said: "${message}"`,
        conversation_id: 'speaking-practice'
      }
    })
    
    if (response.content) {
      chatMessages.value.push({ role: 'ai', text: response.content })
    }
  } catch (error) {
    // 如果AI服务不可用，使用简单回复
    const simpleReplies = [
      "That's interesting! Can you tell me more about it?",
      "Great point! How do you feel about that?",
      "I see. What made you think of that?",
      "That's a good question. Let me think about it.",
      "Could you explain that in more detail?"
    ]
    const reply = simpleReplies[Math.floor(Math.random() * simpleReplies.length)]
    chatMessages.value.push({ role: 'ai', text: reply })
  } finally {
    sending.value = false
    await nextTick()
    scrollToBottom()
  }
}

const scrollToBottom = () => {
  if (chatContainer.value) {
    chatContainer.value.scrollTop = chatContainer.value.scrollHeight
  }
}

onMounted(() => {
  fetchSentences()
})
</script>

<style scoped>
.speaking-practice {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  margin-bottom: 30px;
}

.page-header h1 {
  margin: 0 0 8px;
  font-size: 24px;
  color: #333;
}

.subtitle {
  color: #666;
  margin: 0;
}

.mode-selection {
  display: flex;
  gap: 16px;
  margin-bottom: 24px;
}

.mode-card {
  flex: 1;
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 20px;
  background: #fff;
  border-radius: 12px;
  border: 2px solid #e0e0e0;
  cursor: pointer;
  transition: all 0.3s;
}

.mode-card:hover {
  border-color: #667eea;
  transform: translateY(-2px);
}

.mode-card.active {
  border-color: #667eea;
  background: linear-gradient(135deg, #667eea10, #764ba210);
}

.mode-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
}

.mode-info h3 {
  margin: 0 0 4px;
  font-size: 16px;
  color: #333;
}

.mode-info p {
  margin: 0;
  font-size: 13px;
  color: #999;
}

.main-content {
  background: #fff;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
  min-height: 400px;
}

/* 跟读练习 */
.practice-header {
  display: flex;
  gap: 16px;
  margin-bottom: 24px;
}

.sentence-card {
  background: #f8f9fa;
  border-radius: 12px;
  padding: 24px;
  text-align: center;
}

.sentence-number {
  font-size: 14px;
  color: #999;
  margin-bottom: 16px;
}

.sentence-content .english {
  font-size: 20px;
  color: #333;
  line-height: 1.6;
  margin: 0 0 12px;
}

.sentence-content .chinese {
  font-size: 16px;
  color: #666;
  margin: 0;
}

.sentence-actions {
  margin-top: 24px;
}

.recording-hint {
  text-align: center;
  padding: 32px;
  margin-top: 24px;
  background: linear-gradient(135deg, #667eea10, #764ba210);
  border-radius: 12px;
}

.hint-icon {
  font-size: 48px;
  margin-bottom: 16px;
}

.recording-hint p {
  margin: 0 0 8px;
  color: #666;
}

.recording-hint .sub-hint {
  font-size: 13px;
  color: #999;
}

/* 情景对话 */
.scenario-list h3 {
  margin: 0 0 20px;
  font-size: 18px;
  color: #333;
}

.scenario-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
}

.scenario-card {
  display: flex;
  gap: 16px;
  padding: 20px;
  background: #f8f9fa;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
}

.scenario-card:hover {
  background: #f0f0f0;
  transform: translateY(-2px);
}

.scenario-emoji {
  font-size: 40px;
}

.scenario-info h4 {
  margin: 0 0 8px;
  font-size: 16px;
  color: #333;
}

.scenario-info p {
  margin: 0 0 12px;
  font-size: 13px;
  color: #666;
}

.scenario-meta {
  display: flex;
  align-items: center;
  gap: 12px;
}

.scenario-meta .category {
  font-size: 12px;
  color: #999;
}

.dialogue-header {
  display: flex;
  align-items: center;
  gap: 16px;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #f0f0f0;
}

.dialogue-header h3 {
  margin: 0;
  font-size: 18px;
  color: #333;
}

.role-info {
  display: flex;
  gap: 24px;
  margin-bottom: 24px;
}

.role {
  flex: 1;
  padding: 16px;
  border-radius: 8px;
  text-align: center;
}

.user-role {
  background: linear-gradient(135deg, #667eea20, #764ba220);
}

.ai-role {
  background: linear-gradient(135deg, #f093fb20, #f5576c20);
}

.role-label {
  display: block;
  font-size: 12px;
  color: #999;
  margin-bottom: 4px;
}

.role-name {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.dialogue-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
  max-height: 400px;
  overflow-y: auto;
}

.dialogue-line {
  display: flex;
  gap: 12px;
  padding: 12px;
  border-radius: 8px;
}

.user-line {
  background: #f0f4ff;
}

.ai-line {
  background: #fff5f5;
}

.line-avatar {
  font-size: 24px;
}

.line-content {
  flex: 1;
}

.line-text {
  margin: 0 0 8px;
  color: #333;
}

.dialogue-actions {
  margin-top: 24px;
  text-align: center;
}

/* 自由对话 */
.free-chat {
  display: flex;
  flex-direction: column;
  height: 500px;
}

.chat-messages {
  flex: 1;
  overflow-y: auto;
  padding: 16px;
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.chat-empty {
  text-align: center;
  padding: 40px;
  color: #666;
}

.chat-empty p {
  margin: 8px 0;
}

.chat-empty .hint {
  font-size: 13px;
  color: #999;
}

.chat-message {
  display: flex;
  gap: 12px;
  max-width: 80%;
}

.user-message {
  align-self: flex-end;
  flex-direction: row-reverse;
}

.ai-message {
  align-self: flex-start;
}

.message-avatar {
  font-size: 24px;
}

.message-content {
  padding: 12px 16px;
  border-radius: 12px;
  background: #f0f0f0;
}

.user-message .message-content {
  background: #667eea;
  color: #fff;
}

.message-content p {
  margin: 0;
}

.chat-input {
  padding: 16px;
  border-top: 1px solid #f0f0f0;
}

/* AI评分区域样式 */
.ai-assessment-section {
  margin-top: 24px;
  padding: 24px;
  background: linear-gradient(135deg, #f5f7fa, #e4e8f0);
  border-radius: 16px;
}

.assessment-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}

.assessment-header h4 {
  margin: 0;
  font-size: 18px;
  color: #333;
}

.recording-controls {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
  padding: 20px;
}

.recording-controls .el-button {
  width: 80px;
  height: 80px;
  font-size: 32px;
}

.recording-status {
  font-size: 14px;
  color: #666;
}

/* 评分结果 */
.assessment-result {
  margin-top: 24px;
  padding: 20px;
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.05);
}

.score-overview {
  display: flex;
  gap: 32px;
  align-items: center;
}

.main-score {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 20px 30px;
  border-radius: 16px;
  background: #f0f0f0;
}

.main-score.excellent { background: linear-gradient(135deg, #67c23a, #85ce61); color: #fff; }
.main-score.good { background: linear-gradient(135deg, #409eff, #66b1ff); color: #fff; }
.main-score.fair { background: linear-gradient(135deg, #e6a23c, #ebb563); color: #fff; }
.main-score.pass { background: linear-gradient(135deg, #f56c6c, #f78989); color: #fff; }
.main-score.poor { background: linear-gradient(135deg, #909399, #a6a9ad); color: #fff; }

.score-value {
  font-size: 48px;
  font-weight: 700;
  line-height: 1;
}

.score-label {
  font-size: 14px;
  margin-top: 8px;
  opacity: 0.9;
}

.score-details {
  flex: 1;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.score-item {
  display: flex;
  align-items: center;
  gap: 12px;
}

.score-item .item-label {
  width: 60px;
  font-size: 14px;
  color: #666;
}

.score-item .el-progress {
  flex: 1;
}

.feedback-section {
  margin-top: 20px;
  padding: 16px;
  background: #f9f9f9;
  border-radius: 8px;
}

.feedback-text {
  margin: 0;
  font-size: 16px;
  color: #333;
}

.word-scores {
  margin-top: 20px;
}

.word-scores h5 {
  margin: 0 0 12px;
  font-size: 14px;
  color: #666;
}

.word-score-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.word-score-item {
  padding: 4px 12px;
  border-radius: 16px;
  font-size: 14px;
}

.word-score-item.correct {
  background: #e8f5e9;
  color: #2e7d32;
}

.word-score-item.partial {
  background: #fff3e0;
  color: #ef6c00;
}

.word-score-item.incorrect {
  background: #ffebee;
  color: #c62828;
}

.word-score-item small {
  font-size: 11px;
  opacity: 0.7;
}

.suggestions {
  margin-top: 20px;
}

.suggestions h5 {
  margin: 0 0 12px;
  font-size: 14px;
  color: #666;
}

.suggestions ul {
  margin: 0;
  padding-left: 20px;
}

.suggestions li {
  margin-bottom: 8px;
  color: #555;
  line-height: 1.6;
}

@media (max-width: 768px) {
  .score-overview {
    flex-direction: column;
  }
  
  .main-score {
    width: 100%;
  }
  
  .score-details {
    width: 100%;
  }
}
</style>
