<template>
  <div class="word-list-page">
    <!-- 顶部操作栏 -->
    <div class="top-bar">
      <div class="page-title">
        <h2>📖 单词学习</h2>
        <span class="subtitle">选择词库开始学习</span>
      </div>
      <div class="actions">
        <el-input
          v-model="searchKeyword"
          placeholder="搜索单词..."
          :prefix-icon="Search"
          clearable
          style="width: 200px"
          @input="handleSearch"
        />
      </div>
    </div>

    <!-- 词库选择 -->
    <div class="book-section">
      <h3>📚 选择词库</h3>
      <div class="book-list">
        <div 
          v-for="book in books" 
          :key="book.book_id"
          class="book-card"
          :class="{ active: selectedBook === book.book_id }"
          @click="selectBook(book)"
        >
          <div class="book-icon">
            {{ book.book_id.includes('CET4') ? '4️⃣' : book.book_id.includes('CET6') ? '6️⃣' : '📖' }}
          </div>
          <div class="book-info">
            <div class="book-name">{{ book.book_name }}</div>
            <div class="book-count">{{ book.word_count }} 词</div>
          </div>
          <div class="book-progress" v-if="selectedBook === book.book_id">
            <el-icon><Check /></el-icon>
          </div>
        </div>
      </div>
    </div>

    <!-- 学习模式选择 -->
    <div class="mode-section" v-if="selectedBook">
      <h3>🎯 学习模式</h3>
      <div class="mode-cards">
        <div class="mode-card" @click="startLearnNew">
          <div class="mode-icon">🆕</div>
          <div class="mode-title">学习新词</div>
          <div class="mode-desc">学习未掌握的新单词</div>
        </div>
        <div class="mode-card" @click="startReview">
          <div class="mode-icon">🔄</div>
          <div class="mode-title">复习单词</div>
          <div class="mode-desc">复习今日待复习单词</div>
        </div>
        <div class="mode-card" @click="startRandom">
          <div class="mode-icon">🎲</div>
          <div class="mode-title">随机练习</div>
          <div class="mode-desc">随机抽取单词练习</div>
        </div>
      </div>
    </div>

    <!-- 单词列表 -->
    <div class="words-section">
      <div class="section-header">
        <h3>� 单词列表</h3>
        <span class="count">共 {{ total }} 个单词</span>
      </div>
      
      <div class="word-cards" v-loading="loading">
        <div 
          v-for="word in words" 
          :key="word.id"
          class="word-card"
          @click="showWordDetail(word)"
        >
          <div class="word-main">
            <span class="word-text">{{ word.word }}</span>
            <span class="word-phonetic">[{{ word.us_phonetic || word.uk_phonetic }}]</span>
          </div>
          <div class="word-meaning">{{ word.definition_cn }}</div>
          <div class="word-tags">
            <el-tag size="small" type="info">{{ word.book_name }}</el-tag>
          </div>
        </div>
        <el-empty v-if="words.length === 0 && !loading" description="暂无单词" />
      </div>

      <!-- 分页 -->
      <div class="pagination" v-if="total > pageSize">
        <el-pagination
          v-model:current-page="currentPage"
          :page-size="pageSize"
          :total="total"
          layout="prev, pager, next"
          @current-change="loadWords"
        />
      </div>
    </div>

    <!-- 单词详情弹窗 -->
    <el-dialog v-model="showDetail" :title="currentWord?.word" width="500px">
      <div class="word-detail" v-if="currentWord">
        <div class="detail-section">
          <div class="phonetic">
            <span>🇬🇧 {{ currentWord.uk_phonetic }}</span>
            <span>🇺🇸 {{ currentWord.us_phonetic }}</span>
            <el-button 
              type="primary" 
              size="small" 
              circle 
              @click="playAudio(currentWord.word)"
            >
              <el-icon><Headset /></el-icon>
            </el-button>
          </div>
        </div>

        <div class="detail-section">
          <label>📖 释义</label>
          <p class="meaning-cn">{{ currentWord.definition_cn }}</p>
          <p class="meaning-en" v-if="currentWord.definition">{{ currentWord.definition }}</p>
        </div>

        <div class="detail-section" v-if="currentWord.example_sentence">
          <label>📝 例句</label>
          <p class="example">{{ currentWord.example_sentence }}</p>
          <p class="example-cn">{{ currentWord.example_translation }}</p>
        </div>

        <div class="detail-section" v-if="currentWord.phrases">
          <label>💬 短语</label>
          <p class="phrases">{{ currentWord.phrases }}</p>
        </div>

        <div class="detail-section" v-if="currentWord.synonyms">
          <label>🔗 同义词</label>
          <p>{{ currentWord.synonyms }}</p>
        </div>
      </div>
      <template #footer>
        <el-button @click="showDetail = false">关闭</el-button>
        <el-button type="primary" @click="addToLearn(currentWord)">
          添加到学习列表
        </el-button>
      </template>
    </el-dialog>

    <!-- AI 助手浮动按钮 -->
    <div class="ai-assistant-btn" @click="showAiAssistant = true">
      <span>🤖</span>
    </div>

    <!-- AI 助手对话框 -->
    <el-drawer
      v-model="showAiAssistant"
      title="🤖 AI 单词助手"
      direction="rtl"
      size="400px"
    >
      <div class="ai-assistant">
        <div class="ai-intro">
          <p>我是你的 AI 单词学习助手，可以帮你：</p>
          <div class="ai-actions">
            <el-button size="small" @click="setAiAction('explain')">📚 词义详解</el-button>
            <el-button size="small" @click="setAiAction('example')">💬 例句造句</el-button>
            <el-button size="small" @click="setAiAction('expand')">🔍 词根词缀</el-button>
            <el-button size="small" @click="setAiAction('correct')">✅ 用法辨析</el-button>
            <el-button size="small" @click="setAiAction('translate')">🌐 翻译解释</el-button>
            <el-button size="small" @click="setAiAction('memorize')">🧠 记忆技巧</el-button>
          </div>
        </div>
        
        <div class="ai-input">
          <el-input
            v-model="aiInput"
            type="textarea"
            :rows="3"
            :placeholder="aiPlaceholder"
          />
          <el-button 
            type="primary" 
            @click="askAi" 
            :loading="aiLoading"
            :disabled="!aiInput.trim()"
          >
            发送
          </el-button>
        </div>
        
        <div class="ai-response" v-if="aiResponse">
          <h4>AI 回复：</h4>
          <div class="response-content" v-html="aiResponse"></div>
        </div>
      </div>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Search, Check, Headset } from '@element-plus/icons-vue'
import { wordApi } from '@/api/words'
import { notesApi } from '@/api/learning'

const router = useRouter()

// 状态
const books = ref([])
const selectedBook = ref('')
const words = ref([])
const loading = ref(false)
const total = ref(0)
const currentPage = ref(1)
const pageSize = 20
const searchKeyword = ref('')
const showDetail = ref(false)
const currentWord = ref(null)

// AI 助手状态
const showAiAssistant = ref(false)
const aiInput = ref('')
const aiAction = ref('explain')
const aiResponse = ref('')
const aiLoading = ref(false)

const aiPlaceholder = computed(() => {
  const placeholders = {
    'explain': '输入想了解的单词，如: abandon',
    'example': '输入需要例句的单词，如: determine',
    'expand': '输入想了解词根词缀的单词，如: international',
    'correct': '输入想辨析的词汇，如: affect 和 effect',
    'translate': '输入需要翻译的内容...',
    'memorize': '输入想记忆的单词，如: magnificent'
  }
  return placeholders[aiAction.value] || '输入你的问题...'
})

// 加载词库列表
const loadBooks = async () => {
  try {
    const res = await wordApi.getBooks()
    books.value = res  // request.js已处理，直接是数据
    if (books.value.length > 0) {
      selectBook(books.value[0])
    }
  } catch (error) {
    console.error('加载词库失败', error)
  }
}

// 选择词库
const selectBook = (book) => {
  selectedBook.value = book.book_id
  currentPage.value = 1
  loadWords()
}

// 加载单词列表
const loadWords = async () => {
  loading.value = true
  try {
    const params = {
      book_id: selectedBook.value,
      skip: (currentPage.value - 1) * pageSize,
      limit: pageSize
    }
    if (searchKeyword.value) {
      params.search = searchKeyword.value
    }
    const res = await wordApi.getWords(params)
    words.value = res  // request.js已处理，直接是数据
    // 估算总数
    total.value = books.value.find(b => b.book_id === selectedBook.value)?.word_count || 0
  } catch (error) {
    console.error('加载单词失败', error)
  } finally {
    loading.value = false
  }
}

// 搜索
let searchTimer = null
const handleSearch = () => {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    currentPage.value = 1
    loadWords()
  }, 300)
}

// 显示单词详情
const showWordDetail = (word) => {
  currentWord.value = word
  showDetail.value = true
}

// 播放发音
const playAudio = (word) => {
  const audio = new Audio(`https://dict.youdao.com/dictvoice?audio=${word}&type=2`)
  audio.play()
}

// 添加到学习列表
const addToLearn = async (word) => {
  try {
    await wordApi.learnWord(word.id)
    ElMessage.success('已添加到学习列表')
    showDetail.value = false
  } catch (error) {
    ElMessage.error('添加失败')
  }
}

// 开始学习新词
const startLearnNew = () => {
  router.push({ path: '/words/learn', query: { book_id: selectedBook.value } })
}

// 开始复习
const startReview = () => {
  router.push('/words/review')
}

// 随机练习
const startRandom = () => {
  router.push({ path: '/words/learn', query: { book_id: selectedBook.value, mode: 'random' } })
}

// AI 助手功能
const setAiAction = (action) => {
  aiAction.value = action
  aiResponse.value = ''
}

const askAi = async () => {
  if (!aiInput.value.trim()) return
  
  aiLoading.value = true
  aiResponse.value = ''
  try {
    const result = await notesApi.aiAssist({
      content: aiInput.value,
      action: aiAction.value,
      context: currentWord.value ? `当前单词: ${currentWord.value.word} - ${currentWord.value.definition_cn}` : ''
    })
    // 简单格式化响应，将换行转为 <br>
    aiResponse.value = result.response.replace(/\n/g, '<br>')
  } catch (error) {
    ElMessage.error('AI 助手暂时不可用')
  } finally {
    aiLoading.value = false
  }
}

// 快速查询当前单词
const quickAskWord = () => {
  if (currentWord.value) {
    aiInput.value = currentWord.value.word
    showAiAssistant.value = true
  }
}

onMounted(() => {
  loadBooks()
})
</script>

<style scoped>
.word-list-page {
  padding: 20px;
}

.top-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-title h2 {
  margin: 0;
  font-size: 24px;
}

.subtitle {
  color: #909399;
  font-size: 14px;
}

/* 词库选择 */
.book-section {
  margin-bottom: 24px;
}

.book-section h3 {
  margin-bottom: 16px;
  color: #303133;
}

.book-list {
  display: flex;
  gap: 16px;
  flex-wrap: wrap;
}

.book-card {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 16px 20px;
  background: white;
  border-radius: 12px;
  border: 2px solid #e4e7ed;
  cursor: pointer;
  transition: all 0.3s;
  min-width: 200px;
}

.book-card:hover {
  border-color: #409eff;
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.15);
}

.book-card.active {
  border-color: #409eff;
  background: linear-gradient(135deg, #409eff10 0%, #409eff05 100%);
}

.book-icon {
  font-size: 32px;
}

.book-info {
  flex: 1;
}

.book-name {
  font-weight: 600;
  color: #303133;
  margin-bottom: 4px;
}

.book-count {
  font-size: 13px;
  color: #909399;
}

.book-progress {
  color: #409eff;
  font-size: 20px;
}

/* 学习模式 */
.mode-section {
  margin-bottom: 24px;
}

.mode-section h3 {
  margin-bottom: 16px;
  color: #303133;
}

.mode-cards {
  display: flex;
  gap: 16px;
}

.mode-card {
  flex: 1;
  padding: 24px;
  background: white;
  border-radius: 12px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
  border: 1px solid #e4e7ed;
}

.mode-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.1);
}

.mode-card:nth-child(1):hover {
  border-color: #67c23a;
  background: linear-gradient(135deg, #67c23a10 0%, #67c23a05 100%);
}

.mode-card:nth-child(2):hover {
  border-color: #409eff;
  background: linear-gradient(135deg, #409eff10 0%, #409eff05 100%);
}

.mode-card:nth-child(3):hover {
  border-color: #e6a23c;
  background: linear-gradient(135deg, #e6a23c10 0%, #e6a23c05 100%);
}

.mode-icon {
  font-size: 40px;
  margin-bottom: 12px;
}

.mode-title {
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  margin-bottom: 8px;
}

.mode-desc {
  font-size: 13px;
  color: #909399;
}

/* 单词列表 */
.words-section {
  background: white;
  border-radius: 12px;
  padding: 20px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
}

.section-header h3 {
  margin: 0;
}

.count {
  color: #909399;
  font-size: 14px;
}

.word-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 16px;
  min-height: 200px;
}

.word-card {
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.3s;
}

.word-card:hover {
  background: #ecf5ff;
  transform: translateY(-2px);
}

.word-main {
  display: flex;
  align-items: baseline;
  gap: 8px;
  margin-bottom: 8px;
}

.word-text {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

.word-phonetic {
  font-size: 13px;
  color: #909399;
}

.word-meaning {
  font-size: 14px;
  color: #606266;
  margin-bottom: 8px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.pagination {
  margin-top: 20px;
  display: flex;
  justify-content: center;
}

/* 单词详情弹窗 */
.word-detail {
  padding: 10px 0;
}

.detail-section {
  margin-bottom: 20px;
}

.detail-section label {
  display: block;
  font-weight: 600;
  color: #409eff;
  margin-bottom: 8px;
  font-size: 14px;
}

.phonetic {
  display: flex;
  align-items: center;
  gap: 16px;
  font-size: 16px;
  color: #606266;
}

.meaning-cn {
  font-size: 16px;
  color: #303133;
  margin: 0 0 8px 0;
}

.meaning-en {
  font-size: 14px;
  color: #909399;
  font-style: italic;
  margin: 0;
}

.example {
  font-size: 14px;
  color: #303133;
  margin: 0 0 4px 0;
  line-height: 1.6;
}

.example-cn {
  font-size: 13px;
  color: #909399;
  margin: 0;
}

.phrases {
  font-size: 14px;
  color: #606266;
  white-space: pre-line;
  line-height: 1.8;
  margin: 0;
}

/* AI 助手按钮 */
.ai-assistant-btn {
  position: fixed;
  right: 30px;
  bottom: 30px;
  width: 56px;
  height: 56px;
  border-radius: 50%;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  box-shadow: 0 4px 16px rgba(102, 126, 234, 0.4);
  transition: all 0.3s;
  z-index: 100;
}

.ai-assistant-btn:hover {
  transform: scale(1.1);
}

.ai-assistant-btn span {
  font-size: 24px;
}

/* AI 助手抽屉 */
.ai-assistant {
  padding: 10px;
}

.ai-intro p {
  margin: 0 0 12px 0;
  color: #606266;
}

.ai-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-bottom: 20px;
}

.ai-input {
  display: flex;
  flex-direction: column;
  gap: 12px;
  margin-bottom: 20px;
}

.ai-response {
  background: #f5f7fa;
  border-radius: 8px;
  padding: 16px;
  max-height: 400px;
  overflow-y: auto;
}

.ai-response h4 {
  margin: 0 0 12px 0;
  font-size: 14px;
  color: #409eff;
}

.response-content {
  font-size: 14px;
  line-height: 1.8;
  color: #303133;
}
</style>
