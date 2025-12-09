<template>
  <div class="reading-practice">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-content">
        <h1>📖 阅读学习</h1>
        <p class="subtitle">提升英语阅读理解能力，拓展词汇量</p>
      </div>
    </div>

    <!-- 筛选区域 -->
    <div class="filter-section">
      <el-select v-model="filters.difficulty" placeholder="难度等级" clearable @change="fetchArticles">
        <el-option label="初级 (CET-4)" value="easy" />
        <el-option label="中级 (CET-6)" value="medium" />
        <el-option label="高级 (考研/雅思)" value="hard" />
      </el-select>
      <el-select v-model="filters.category" placeholder="文章类型" clearable @change="fetchArticles">
        <el-option label="科技前沿" value="technology" />
        <el-option label="社会热点" value="society" />
        <el-option label="文化历史" value="culture" />
        <el-option label="商业经济" value="business" />
        <el-option label="教育学术" value="education" />
        <el-option label="自然环境" value="nature" />
      </el-select>
    </div>

    <div class="main-content">
      <!-- 文章列表 -->
      <div class="article-list" v-if="!currentArticle" v-loading="loading">
        <el-row :gutter="20">
          <el-col :span="8" v-for="article in articles" :key="article.id">
            <el-card class="article-card" shadow="hover" @click="selectArticle(article)">
              <div class="article-cover" :class="article.category">
                <span class="cover-icon">{{ getCategoryIcon(article.category) }}</span>
                <span class="difficulty-badge" :class="article.difficulty">
                  {{ getDifficultyLabel(article.difficulty) }}
                </span>
              </div>
              <div class="article-info">
                <h3 class="article-title">{{ article.title }}</h3>
                <p class="article-summary">{{ article.summary }}</p>
                <div class="article-meta">
                  <span class="category">
                    <el-icon><Folder /></el-icon>
                    {{ getCategoryLabel(article.category) }}
                  </span>
                  <span class="word-count">
                    <el-icon><Document /></el-icon>
                    {{ article.word_count }} 词
                  </span>
                  <span class="time">
                    <el-icon><Clock /></el-icon>
                    约 {{ article.read_time }} 分钟
                  </span>
                </div>
              </div>
            </el-card>
          </el-col>
        </el-row>

        <el-empty v-if="articles.length === 0 && !loading" description="暂无阅读文章" />
      </div>

      <!-- 阅读区域 -->
      <div class="reading-area" v-else>
        <!-- 返回按钮 -->
        <div class="reading-header">
          <el-button @click="currentArticle = null" text>
            <el-icon><ArrowLeft /></el-icon>
            返回文章列表
          </el-button>
          <div class="reading-tools">
            <el-button-group>
              <el-tooltip content="调整字体大小">
                <el-dropdown @command="setFontSize">
                  <el-button>
                    <el-icon><Edit /></el-icon>
                    字号
                  </el-button>
                  <template #dropdown>
                    <el-dropdown-menu>
                      <el-dropdown-item command="small">小</el-dropdown-item>
                      <el-dropdown-item command="medium">中</el-dropdown-item>
                      <el-dropdown-item command="large">大</el-dropdown-item>
                    </el-dropdown-menu>
                  </template>
                </el-dropdown>
              </el-tooltip>
              <el-tooltip content="显示/隐藏译文">
                <el-button @click="showTranslation = !showTranslation" :type="showTranslation ? 'primary' : 'default'">
                  <el-icon><Switch /></el-icon>
                  {{ showTranslation ? '隐藏译文' : '显示译文' }}
                </el-button>
              </el-tooltip>
            </el-button-group>
          </div>
        </div>

        <div class="reading-content-wrapper">
          <!-- 文章内容 -->
          <div class="article-content-area">
            <div class="article-header">
              <h2>{{ currentArticle.title }}</h2>
              <div class="article-meta-detail">
                <el-tag :type="getDifficultyType(currentArticle.difficulty)" size="small">
                  {{ getDifficultyLabel(currentArticle.difficulty) }}
                </el-tag>
                <span>
                  <el-icon><Folder /></el-icon>
                  {{ getCategoryLabel(currentArticle.category) }}
                </span>
                <span>
                  <el-icon><Document /></el-icon>
                  {{ currentArticle.word_count }} 词
                </span>
                <span>
                  <el-icon><Clock /></el-icon>
                  约 {{ currentArticle.read_time }} 分钟
                </span>
              </div>
            </div>

            <div class="article-text" :class="[`font-${fontSize}`]">
              <div v-for="(paragraph, index) in contentParagraphs" :key="index" class="paragraph-block">
                <p class="english-text">{{ paragraph }}</p>
                <p class="chinese-text" v-if="showTranslation && translationParagraphs[index]">
                  {{ translationParagraphs[index] }}
                </p>
              </div>
            </div>
          </div>

          <!-- 练习区域 -->
          <div class="exercise-section" v-if="questions.length > 0">
            <h3>📝 阅读理解</h3>
            <div class="question-list">
              <div 
                v-for="(question, index) in questions" 
                :key="index"
                class="question-item"
                :class="{ 
                  correct: showResult && answers[index] === question.answer,
                  wrong: showResult && answers[index] && answers[index] !== question.answer
                }"
              >
                <p class="question-text">{{ index + 1 }}. {{ question.text }}</p>
                <el-radio-group v-model="answers[index]" :disabled="showResult">
                  <el-radio 
                    v-for="option in question.options" 
                    :key="option.key"
                    :label="option.key"
                    class="option-item"
                  >
                    {{ option.key }}. {{ option.text }}
                  </el-radio>
                </el-radio-group>
                <div v-if="showResult" class="answer-feedback">
                  <template v-if="answers[index] === question.answer">
                    <el-tag type="success" size="small">正确</el-tag>
                  </template>
                  <template v-else>
                    <el-tag type="danger" size="small">错误</el-tag>
                    <span class="correct-answer">正确答案：{{ question.answer }}</span>
                  </template>
                  <p class="explanation" v-if="question.explanation">
                    💡 {{ question.explanation }}
                  </p>
                </div>
              </div>
            </div>

            <div class="action-buttons">
              <el-button type="primary" @click="submitAnswers" :disabled="showResult">
                提交答案
              </el-button>
              <el-button @click="retryPractice" v-if="showResult">
                重新练习
              </el-button>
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
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { ArrowLeft, Edit, Switch, Folder, Document, Clock } from '@element-plus/icons-vue'
import { getReadingArticles, savePracticeRecord } from '@/api/english'

// 状态
const loading = ref(false)
const articles = ref([])
const currentArticle = ref(null)
const showTranslation = ref(false)
const fontSize = ref('medium')

// 筛选条件
const filters = ref({
  difficulty: '',
  category: ''
})

// 答题相关
const answers = ref({})
const showResult = ref(false)
const correctCount = ref(0)
const wrongCount = ref(0)

// 解析文章内容（JSON数组）
const contentParagraphs = computed(() => {
  if (!currentArticle.value?.content) return []
  try {
    const content = typeof currentArticle.value.content === 'string'
      ? JSON.parse(currentArticle.value.content)
      : currentArticle.value.content
    return Array.isArray(content) ? content : [content]
  } catch {
    return [currentArticle.value.content]
  }
})

// 解析译文内容
const translationParagraphs = computed(() => {
  if (!currentArticle.value?.translation) return []
  try {
    const translation = typeof currentArticle.value.translation === 'string'
      ? JSON.parse(currentArticle.value.translation)
      : currentArticle.value.translation
    return Array.isArray(translation) ? translation : [translation]
  } catch {
    return [currentArticle.value.translation]
  }
})

// 解析题目
const questions = computed(() => {
  if (!currentArticle.value?.questions) return []
  try {
    return typeof currentArticle.value.questions === 'string'
      ? JSON.parse(currentArticle.value.questions)
      : currentArticle.value.questions
  } catch {
    return []
  }
})

// 获取文章列表
const fetchArticles = async () => {
  loading.value = true
  try {
    const params = {}
    if (filters.value.difficulty) params.difficulty = filters.value.difficulty
    if (filters.value.category) params.category = filters.value.category
    
    const data = await getReadingArticles(params)
    articles.value = data
  } catch (error) {
    console.error('获取文章列表失败:', error)
    ElMessage.error('获取文章列表失败')
  } finally {
    loading.value = false
  }
}

// 选择文章
const selectArticle = (article) => {
  currentArticle.value = article
  answers.value = {}
  showResult.value = false
  showTranslation.value = false
}

// 辅助方法
const getCategoryIcon = (cat) => {
  const icons = {
    technology: '💻',
    society: '🏛️',
    culture: '🎭',
    business: '💼',
    education: '🎓',
    nature: '🌿'
  }
  return icons[cat] || '📄'
}

const getCategoryLabel = (cat) => {
  const labels = {
    technology: '科技前沿',
    society: '社会热点',
    culture: '文化历史',
    business: '商业经济',
    education: '教育学术',
    nature: '自然环境'
  }
  return labels[cat] || cat
}

const getDifficultyLabel = (diff) => {
  const labels = { easy: '初级', medium: '中级', hard: '高级' }
  return labels[diff] || diff
}

const getDifficultyType = (diff) => {
  const types = { easy: 'success', medium: 'warning', hard: 'danger' }
  return types[diff] || 'info'
}

const setFontSize = (size) => {
  fontSize.value = size
}

// 提交答案
const submitAnswers = () => {
  if (questions.value.length === 0) return
  
  let correct = 0
  let wrong = 0
  
  questions.value.forEach((q, index) => {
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
    practice_type: 'reading',
    material_id: currentArticle.value.id,
    score: Math.round((correct / (correct + wrong)) * 100),
    duration: 0
  }).catch(console.error)
}

const retryPractice = () => {
  answers.value = {}
  showResult.value = false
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

onMounted(() => {
  fetchArticles()
})
</script>

<style scoped>
.reading-practice {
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

.filter-section {
  display: flex;
  gap: 16px;
  margin-bottom: 24px;
  flex-wrap: wrap;
}

.article-list {
  min-height: 300px;
}

.article-card {
  cursor: pointer;
  margin-bottom: 20px;
  border-radius: 12px;
  overflow: hidden;
  transition: transform 0.3s, box-shadow 0.3s;
}

.article-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.12);
}

.article-card :deep(.el-card__body) {
  padding: 0;
}

.article-cover {
  height: 140px;
  background: linear-gradient(135deg, #667eea, #764ba2);
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.article-cover.technology {
  background: linear-gradient(135deg, #667eea, #764ba2);
}

.article-cover.society {
  background: linear-gradient(135deg, #f093fb, #f5576c);
}

.article-cover.culture {
  background: linear-gradient(135deg, #4facfe, #00f2fe);
}

.article-cover.business {
  background: linear-gradient(135deg, #43e97b, #38f9d7);
}

.article-cover.education {
  background: linear-gradient(135deg, #fa709a, #fee140);
}

.article-cover.nature {
  background: linear-gradient(135deg, #11998e, #38ef7d);
}

.cover-icon {
  font-size: 48px;
}

.difficulty-badge {
  position: absolute;
  top: 12px;
  right: 12px;
  padding: 4px 12px;
  border-radius: 20px;
  font-size: 12px;
  color: #fff;
  background: rgba(0,0,0,0.3);
}

.difficulty-badge.easy {
  background: rgba(103, 194, 58, 0.9);
}

.difficulty-badge.medium {
  background: rgba(230, 162, 60, 0.9);
}

.difficulty-badge.hard {
  background: rgba(245, 108, 108, 0.9);
}

.article-info {
  padding: 16px;
}

.article-title {
  margin: 0 0 8px;
  font-size: 16px;
  color: #333;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.article-summary {
  margin: 0 0 12px;
  font-size: 13px;
  color: #666;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.article-meta {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  font-size: 12px;
  color: #999;
}

.article-meta span {
  display: flex;
  align-items: center;
  gap: 4px;
}

.reading-area {
  background: #fff;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}

.reading-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  padding-bottom: 16px;
  border-bottom: 1px solid #f0f0f0;
}

.article-header {
  margin-bottom: 24px;
}

.article-header h2 {
  margin: 0 0 12px;
  font-size: 22px;
  color: #333;
}

.article-meta-detail {
  display: flex;
  align-items: center;
  gap: 16px;
  font-size: 14px;
  color: #666;
}

.article-meta-detail span {
  display: flex;
  align-items: center;
  gap: 4px;
}

.article-text {
  line-height: 1.8;
}

.article-text.font-small {
  font-size: 14px;
}

.article-text.font-medium {
  font-size: 16px;
}

.article-text.font-large {
  font-size: 18px;
}

.paragraph-block {
  margin-bottom: 20px;
  padding: 16px;
  background: #f8f9fa;
  border-radius: 8px;
}

.english-text {
  margin: 0;
  color: #333;
}

.chinese-text {
  margin: 12px 0 0;
  padding-top: 12px;
  border-top: 1px dashed #e0e0e0;
  color: #666;
  font-size: 0.9em;
}

.exercise-section {
  margin-top: 32px;
  padding-top: 24px;
  border-top: 2px solid #f0f0f0;
}

.exercise-section h3 {
  margin: 0 0 20px;
  font-size: 18px;
  color: #333;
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

.answer-feedback {
  margin-top: 12px;
  padding-top: 12px;
  border-top: 1px dashed #e0e0e0;
}

.correct-answer {
  margin-left: 8px;
  color: #67c23a;
  font-size: 13px;
}

.explanation {
  margin: 8px 0 0;
  font-size: 13px;
  color: #666;
  background: #fff;
  padding: 8px 12px;
  border-radius: 4px;
}

.action-buttons {
  margin-top: 20px;
  display: flex;
  gap: 12px;
}

.result-panel {
  margin-top: 24px;
  padding: 24px;
  background: #fff;
  border-radius: 12px;
  text-align: center;
  border: 1px solid #f0f0f0;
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
</style>
