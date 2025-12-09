<template>
  <div class="ai-advisor-page">
    <!-- 左侧边栏 -->
    <div class="sidebar">
      <!-- 顾问选择 -->
      <div class="advisor-section">
        <h3>🤖 AI 顾问</h3>
        <div class="advisor-list">
          <div 
            v-for="advisor in advisors" 
            :key="advisor.id"
            class="advisor-item"
            :class="{ active: currentAdvisor?.id === advisor.id }"
            @click="selectAdvisor(advisor)"
          >
            <span class="avatar">{{ advisor.avatar }}</span>
            <div class="info">
              <div class="name">{{ advisor.name }}</div>
              <div class="desc">{{ advisor.description }}</div>
            </div>
          </div>
        </div>
      </div>

      <!-- 历史会话 -->
      <div class="conversation-section">
        <div class="section-header">
          <h3>💬 历史对话</h3>
          <el-button 
            v-if="currentAdvisor" 
            type="primary" 
            size="small" 
            @click="createNewConversation"
          >
            <el-icon><Plus /></el-icon>
            新对话
          </el-button>
        </div>
        <div class="conversation-list" v-loading="loadingConversations">
          <div 
            v-for="conv in conversations" 
            :key="conv.id"
            class="conversation-item"
            :class="{ active: currentConversation?.id === conv.id }"
            @click="selectConversation(conv)"
          >
            <div class="conv-avatar">{{ conv.advisorAvatar }}</div>
            <div class="conv-info">
              <div class="conv-title">
                <el-icon v-if="conv.isPinned" class="pin-icon"><Star /></el-icon>
                {{ conv.title }}
              </div>
              <div class="conv-preview">{{ conv.lastMessage || '开始对话...' }}</div>
            </div>
            <el-dropdown trigger="click" @command="handleConversationAction($event, conv)">
              <el-icon class="more-btn" @click.stop><MoreFilled /></el-icon>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item command="pin">
                    {{ conv.isPinned ? '取消置顶' : '置顶' }}
                  </el-dropdown-item>
                  <el-dropdown-item command="rename">重命名</el-dropdown-item>
                  <el-dropdown-item command="delete" divided>
                    <span style="color: #f56c6c">删除</span>
                  </el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
          <el-empty v-if="conversations.length === 0 && !loadingConversations" description="暂无对话" :image-size="60" />
        </div>
      </div>

      <!-- 使用统计 -->
      <div class="usage-section">
        <div class="usage-info">
          <span>今日已用：{{ usageStats.todayUsage || 0 }} / {{ usageStats.dailyLimit || 50 }}</span>
          <el-progress 
            :percentage="usagePercent" 
            :stroke-width="4" 
            :show-text="false"
            :color="usagePercent > 80 ? '#f56c6c' : '#667eea'"
          />
        </div>
      </div>
    </div>

    <!-- 右侧聊天区域 -->
    <div class="chat-area">
      <!-- 未选择顾问时的欢迎页 -->
      <div v-if="!currentConversation" class="welcome-page">
        <div class="welcome-content">
          <h1>👋 欢迎使用 AI 学习顾问</h1>
          <p>选择一位顾问，开始你的个性化咨询</p>
          
          <div class="advisor-cards">
            <div 
              v-for="advisor in advisors" 
              :key="advisor.id"
              class="advisor-card"
              @click="selectAdvisorAndCreate(advisor)"
            >
              <span class="card-avatar">{{ advisor.avatar }}</span>
              <h3>{{ advisor.name }}</h3>
              <p>{{ advisor.description }}</p>
              <div class="suggested-questions">
                <span 
                  v-for="(q, i) in advisor.suggestedQuestions?.slice(0, 2)" 
                  :key="i"
                  class="question-tag"
                >
                  {{ q }}
                </span>
              </div>
            </div>
          </div>
        </div>
      </div>

      <!-- 聊天界面 -->
      <div v-else class="chat-container">
        <!-- 聊天头部 -->
        <div class="chat-header">
          <div class="advisor-info">
            <span class="avatar">{{ currentAdvisor?.avatar }}</span>
            <div class="info">
              <div class="name">{{ currentAdvisor?.name }}</div>
              <div class="status">在线</div>
            </div>
          </div>
          <div class="header-actions">
            <el-tooltip content="新对话">
              <el-button :icon="Plus" circle @click="createNewConversation" />
            </el-tooltip>
          </div>
        </div>

        <!-- 消息列表 -->
        <div class="message-list" ref="messageListRef">
          <div 
            v-for="msg in messages" 
            :key="msg.id"
            class="message-item"
            :class="msg.role"
          >
            <div class="message-avatar">
              <span v-if="msg.role === 'assistant'">{{ currentAdvisor?.avatar }}</span>
              <span v-else>{{ userAvatar }}</span>
            </div>
            <div class="message-content">
              <div class="message-bubble" :class="{ error: msg.isError }">
                <div v-html="renderMarkdown(msg.content)"></div>
              </div>
              <div class="message-time">{{ formatTime(msg.createdAt) }}</div>
            </div>
          </div>

          <!-- AI 正在输入 -->
          <div v-if="isTyping" class="message-item assistant">
            <div class="message-avatar">
              <span>{{ currentAdvisor?.avatar }}</span>
            </div>
            <div class="message-content">
              <div class="message-bubble typing">
                <div class="typing-indicator">
                  <span></span><span></span><span></span>
                </div>
              </div>
            </div>
          </div>

          <!-- 推荐问题 -->
          <div v-if="messages.length <= 1 && suggestedQuestions.length > 0" class="suggested-section">
            <p>你可以试着问我：</p>
            <div class="suggestion-list">
              <el-button 
                v-for="(q, i) in suggestedQuestions" 
                :key="i"
                size="small"
                round
                @click="sendSuggestedQuestion(q)"
              >
                {{ q }}
              </el-button>
            </div>
          </div>
        </div>

        <!-- 输入区域 -->
        <div class="input-area">
          <el-input
            v-model="inputMessage"
            type="textarea"
            :rows="2"
            :autosize="{ minRows: 1, maxRows: 4 }"
            placeholder="输入你的问题..."
            @keydown.enter.exact.prevent="sendMessage"
            :disabled="isSending"
          />
          <el-button 
            type="primary" 
            :icon="Promotion" 
            :loading="isSending"
            :disabled="!inputMessage.trim()"
            @click="sendMessage"
          >
            发送
          </el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, nextTick, watch } from 'vue'
import { Plus, Star, MoreFilled, Promotion } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { aiApi, streamChat } from '@/api/ai'
import { useUserStore } from '@/store/user'
import { marked } from 'marked'

const userStore = useUserStore()
const userAvatar = computed(() => userStore.userInfo?.username?.[0]?.toUpperCase() || '👤')

// 状态
const advisors = ref([])
const conversations = ref([])
const messages = ref([])
const usageStats = ref({})

const currentAdvisor = ref(null)
const currentConversation = ref(null)
const suggestedQuestions = ref([])

const inputMessage = ref('')
const isSending = ref(false)
const isTyping = ref(false)
const loadingConversations = ref(false)

const messageListRef = ref(null)

// 打字机效果队列
const typingQueue = []
let typingTimer = null
let currentTypingMsg = null

// 计算使用百分比
const usagePercent = computed(() => {
  const { todayUsage = 0, dailyLimit = 50 } = usageStats.value
  if (dailyLimit <= 0) return 0
  return Math.min(100, (todayUsage / dailyLimit) * 100)
})

// 格式化时间
const formatTime = (timeStr) => {
  if (!timeStr) return ''
  
  let date
  // 检查时间字符串是否包含时区信息
  if (timeStr.endsWith('Z') || timeStr.includes('+') || /T\d{2}:\d{2}:\d{2}.*-\d{2}/.test(timeStr)) {
    // 已包含时区信息，直接解析
    date = new Date(timeStr)
  } else {
    // 不含时区信息，后端存储的是 UTC 时间，添加 Z 后缀
    date = new Date(timeStr + 'Z')
  }
  
  const now = new Date()
  const diff = now - date
  
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)} 分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)} 小时前`
  return date.toLocaleString('zh-CN', { month: 'numeric', day: 'numeric', hour: '2-digit', minute: '2-digit' })
}

// 渲染 Markdown
const renderMarkdown = (content) => {
  if (!content) return ''
  return marked(content, { breaks: true })
}

// 滚动到底部
const scrollToBottom = (force = false) => {
  nextTick(() => {
    if (messageListRef.value) {
      const el = messageListRef.value
      // 使用 requestAnimationFrame 确保 DOM 更新后滚动
      requestAnimationFrame(() => {
        el.scrollTo({
          top: el.scrollHeight,
          behavior: force ? 'auto' : 'smooth'
        })
      })
    }
  })
}

// 获取顾问列表
const fetchAdvisors = async () => {
  try {
    advisors.value = await aiApi.getAdvisors()
  } catch (error) {
    console.error('获取顾问列表失败:', error)
  }
}

// 获取会话列表
const fetchConversations = async () => {
  loadingConversations.value = true
  try {
    const data = await aiApi.getConversations()
    conversations.value = data.items || []
  } catch (error) {
    console.error('获取会话列表失败:', error)
  } finally {
    loadingConversations.value = false
  }
}

// 获取使用统计
const fetchUsageStats = async () => {
  try {
    usageStats.value = await aiApi.getUsageStats()
  } catch (error) {
    console.error('获取使用统计失败:', error)
  }
}

// 获取消息列表
const fetchMessages = async (conversationId) => {
  try {
    const data = await aiApi.getMessages(conversationId)
    messages.value = data.items || []
    // 确保消息加载后滚动到底部
    nextTick(() => {
      scrollToBottom(true)
    })
  } catch (error) {
    console.error('获取消息失败:', error)
    ElMessage.error('加载消息失败')
  }
}

// 选择顾问
const selectAdvisor = (advisor) => {
  currentAdvisor.value = advisor
  suggestedQuestions.value = advisor.suggestedQuestions || []
  
  // 筛选该顾问的会话
  const advisorConversations = conversations.value.filter(c => c.advisorId === advisor.id)
  if (advisorConversations.length > 0) {
    selectConversation(advisorConversations[0])
  } else {
    currentConversation.value = null
    messages.value = []
  }
}

// 选择顾问并创建新会话
const selectAdvisorAndCreate = async (advisor) => {
  currentAdvisor.value = advisor
  suggestedQuestions.value = advisor.suggestedQuestions || []
  await createNewConversation()
}

// 选择会话
const selectConversation = async (conv) => {
  currentConversation.value = conv
  
  // 更新当前顾问
  const advisor = advisors.value.find(a => a.id === conv.advisorId)
  if (advisor) {
    currentAdvisor.value = advisor
    suggestedQuestions.value = advisor.suggestedQuestions || []
  }
  
  await fetchMessages(conv.id)
}

// 创建新会话
const createNewConversation = async () => {
  if (!currentAdvisor.value) {
    ElMessage.warning('请先选择一位顾问')
    return
  }
  
  try {
    const data = await aiApi.createConversation(currentAdvisor.value.id)
    currentConversation.value = {
      id: data.id,
      title: data.title,
      advisorId: data.advisorId,
      advisorName: data.advisorName,
      advisorAvatar: data.advisorAvatar
    }
    suggestedQuestions.value = data.suggestedQuestions || []
    
    // 从后端加载消息（包含欢迎消息）
    await fetchMessages(data.id)
    
    // 刷新会话列表
    await fetchConversations()
  } catch (error) {
    console.error('创建会话失败:', error)
    ElMessage.error('创建会话失败')
  }
}

// 发送消息
const sendMessage = async () => {
  const content = inputMessage.value.trim()
  if (!content || isSending.value) return
  
  if (!currentConversation.value) {
    ElMessage.warning('请先开始一个对话')
    return
  }
  
  // 检查使用限额
  if (usageStats.value.remaining === 0) {
    ElMessage.warning('今日对话次数已达上限')
    return
  }
  
  // 添加用户消息（临时ID）
  const tempUserId = Date.now()
  const userMsg = {
    id: tempUserId,
    role: 'user',
    content,
    createdAt: new Date().toISOString()
  }
  messages.value.push(userMsg)
  
  inputMessage.value = ''
  isSending.value = true
  isTyping.value = true
  scrollToBottom()
  
  // AI 回复消息占位
  const tempAiId = Date.now() + 1
  let aiMsg = null
  let targetContent = ''
  let displayedContent = ''
  
  // 停止之前的打字效果
  if (typingTimer) {
    clearInterval(typingTimer)
    typingTimer = null
  }
  typingQueue.length = 0
  
  // 打字机效果函数
  const startTyping = () => {
    if (typingTimer) return
    
    typingTimer = setInterval(() => {
      if (displayedContent.length < targetContent.length) {
        // 每次显示3-5个字符，速度更快
        const charsToAdd = Math.min(3 + Math.floor(Math.random() * 3), targetContent.length - displayedContent.length)
        displayedContent = targetContent.substring(0, displayedContent.length + charsToAdd)
        
        if (aiMsg) {
          aiMsg.content = displayedContent
          nextTick(() => scrollToBottom())
        }
      } else {
        // 显示完成，停止定时器
        if (typingTimer) {
          clearInterval(typingTimer)
          typingTimer = null
        }
      }
    }, 30) // 每30ms更新一次
  }
  
  try {
    // 使用流式响应
    await streamChat(
      currentConversation.value.id,
      content,
      // onChunk - 累积内容但不立即全部显示
      (chunk) => {
        targetContent += chunk
        
        if (!aiMsg) {
          isTyping.value = false
          aiMsg = {
            id: tempAiId,
            role: 'assistant',
            content: '',
            createdAt: new Date().toISOString()
          }
          messages.value.push(aiMsg)
          currentTypingMsg = aiMsg
          startTyping()
        }
      },
      // onComplete
      () => {
        // 停止打字效果
        if (typingTimer) {
          clearInterval(typingTimer)
          typingTimer = null
        }
        
        // 确保显示完整内容
        if (aiMsg && targetContent) {
          aiMsg.content = targetContent
        }
        
        isTyping.value = false
        isSending.value = false
        
        // 延迟获取统计，确保后端已保存
        setTimeout(() => {
          fetchUsageStats()
          fetchConversations()
        }, 200)
      },
      // onError
      (error) => {
        isTyping.value = false
        isSending.value = false
        ElMessage.error(error || 'AI 响应失败')
        
        // 添加错误消息
        messages.value.push({
          id: Date.now() + 2,
          role: 'assistant',
          content: '抱歉，我暂时无法回复。请稍后重试。',
          isError: true,
          createdAt: new Date().toISOString()
        })
        scrollToBottom()
      },
      // onTitleUpdate - 更新对话标题
      (newTitle) => {
        if (currentConversation.value) {
          currentConversation.value.title = newTitle
          // 同时更新列表中的对话标题
          const conv = conversations.value.find(c => c.id === currentConversation.value.id)
          if (conv) {
            conv.title = newTitle
          }
        }
      },
      // onUserMessageId - 更新用户消息真实ID
      (realId) => {
        userMsg.id = realId
      },
      // onAssistantMessageId - 更新AI消息真实ID
      (realId) => {
        if (aiMsg) {
          aiMsg.id = realId
        }
      }
    )
  } catch (error) {
    isTyping.value = false
    isSending.value = false
    ElMessage.error('发送失败')
  }
}

// 发送推荐问题
const sendSuggestedQuestion = (question) => {
  inputMessage.value = question
  sendMessage()
}

// 处理会话操作
const handleConversationAction = async (action, conv) => {
  switch (action) {
    case 'pin':
      try {
        await aiApi.togglePinConversation(conv.id)
        conv.isPinned = !conv.isPinned
        await fetchConversations()
      } catch (error) {
        ElMessage.error('操作失败')
      }
      break
      
    case 'rename':
      try {
        const { value } = await ElMessageBox.prompt('请输入新标题', '重命名', {
          inputValue: conv.title,
          inputPattern: /^.{1,100}$/,
          inputErrorMessage: '标题长度1-100个字符'
        })
        await aiApi.updateConversationTitle(conv.id, value)
        conv.title = value
      } catch (e) {
        // 取消
      }
      break
      
    case 'delete':
      try {
        await ElMessageBox.confirm('确定要删除这个对话吗？', '删除确认', {
          type: 'warning'
        })
        await aiApi.deleteConversation(conv.id)
        
        // 如果删除的是当前会话
        if (currentConversation.value?.id === conv.id) {
          currentConversation.value = null
          messages.value = []
        }
        
        await fetchConversations()
        ElMessage.success('删除成功')
      } catch (e) {
        // 取消
      }
      break
  }
}

// 监听消息变化，自动滚动
watch(messages, () => {
  scrollToBottom()
}, { deep: true })

onMounted(async () => {
  await Promise.all([
    fetchAdvisors(),
    fetchConversations(),
    fetchUsageStats()
  ])
})
</script>

<style scoped>
.ai-advisor-page {
  display: flex;
  height: calc(100vh - 120px);
  background: #f5f7fa;
  border-radius: 12px;
  overflow: hidden;
}

/* 左侧边栏 */
.sidebar {
  width: 300px;
  background: #fff;
  border-right: 1px solid #eee;
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  overflow: hidden;
}

.advisor-section {
  padding: 16px;
  border-bottom: 1px solid #f0f0f0;
}

.advisor-section h3 {
  margin: 0 0 12px;
  font-size: 14px;
  color: #666;
}

.advisor-list {
  max-height: 240px;
  overflow-y: auto;
}

.advisor-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.advisor-item:hover {
  background: #f5f7fa;
}

.advisor-item.active {
  background: linear-gradient(135deg, #667eea15, #764ba215);
  border: 1px solid #667eea30;
}

.advisor-item .avatar {
  font-size: 24px;
}

.advisor-item .info {
  flex: 1;
  min-width: 0;
}

.advisor-item .name {
  font-weight: 500;
  color: #333;
  font-size: 14px;
}

.advisor-item .desc {
  font-size: 12px;
  color: #999;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

/* 会话列表 */
.conversation-section {
  flex: 1;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  padding: 16px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 12px;
}

.section-header h3 {
  margin: 0;
  font-size: 14px;
  color: #666;
}

.conversation-list {
  flex: 1;
  overflow-y: auto;
}

.conversation-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.conversation-item:hover {
  background: #f5f7fa;
}

.conversation-item.active {
  background: #667eea10;
}

.conv-avatar {
  font-size: 20px;
}

.conv-info {
  flex: 1;
  min-width: 0;
}

.conv-title {
  font-size: 14px;
  color: #333;
  display: flex;
  align-items: center;
  gap: 4px;
}

.pin-icon {
  color: #e6a23c;
  font-size: 12px;
}

.conv-preview {
  font-size: 12px;
  color: #999;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.more-btn {
  color: #999;
  cursor: pointer;
  padding: 4px;
  border-radius: 4px;
}

.more-btn:hover {
  background: #f0f0f0;
}

/* 使用统计 */
.usage-section {
  padding: 16px;
  border-top: 1px solid #f0f0f0;
}

.usage-info {
  font-size: 12px;
  color: #666;
}

.usage-info span {
  display: block;
  margin-bottom: 8px;
}

/* 右侧聊天区域 */
.chat-area {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #f8f9fa;
  min-width: 0; /* 重要：允许flex子元素收缩 */
  min-height: 0; /* 重要：允许flex子元素收缩 */
  overflow: hidden;
}

/* 欢迎页 */
.welcome-page {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
}

.welcome-content {
  text-align: center;
  max-width: 900px;
}

.welcome-content h1 {
  font-size: 28px;
  color: #333;
  margin-bottom: 12px;
}

.welcome-content > p {
  color: #666;
  margin-bottom: 40px;
}

.advisor-cards {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.advisor-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s;
  border: 2px solid transparent;
}

.advisor-card:hover {
  transform: translateY(-4px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.1);
  border-color: #667eea;
}

.card-avatar {
  font-size: 40px;
  display: block;
  margin-bottom: 12px;
}

.advisor-card h3 {
  margin: 0 0 8px;
  font-size: 16px;
  color: #333;
}

.advisor-card p {
  font-size: 12px;
  color: #999;
  margin-bottom: 12px;
}

.suggested-questions {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
  justify-content: center;
}

.question-tag {
  font-size: 10px;
  color: #667eea;
  background: #667eea10;
  padding: 2px 8px;
  border-radius: 10px;
}

/* 聊天容器 */
.chat-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  background: #fff;
  height: 100%;
  min-height: 0; /* 重要：允许flex子元素收缩 */
  overflow: hidden;
}

.chat-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 16px 20px;
  border-bottom: 1px solid #f0f0f0;
  flex-shrink: 0;
}

.advisor-info {
  display: flex;
  align-items: center;
  gap: 12px;
}

.advisor-info .avatar {
  font-size: 32px;
}

.advisor-info .name {
  font-weight: 600;
  color: #333;
}

.advisor-info .status {
  font-size: 12px;
  color: #67c23a;
}

/* 消息列表 */
.message-list {
  flex: 1;
  overflow-y: auto;
  overflow-x: hidden;
  padding: 20px;
  min-height: 0; /* 重要：允许flex子元素收缩 */
  scroll-behavior: smooth;
}

/* 自定义滚动条 */
.message-list::-webkit-scrollbar {
  width: 6px;
}

.message-list::-webkit-scrollbar-track {
  background: transparent;
}

.message-list::-webkit-scrollbar-thumb {
  background: #ddd;
  border-radius: 3px;
}

.message-list::-webkit-scrollbar-thumb:hover {
  background: #ccc;
}

.message-item {
  display: flex;
  gap: 12px;
  margin-bottom: 20px;
}

.message-item.user {
  flex-direction: row-reverse;
}

.message-avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: #f0f0f0;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 18px;
  flex-shrink: 0;
}

.message-item.user .message-avatar {
  background: #667eea;
  color: #fff;
  font-size: 14px;
  font-weight: 600;
}

.message-content {
  max-width: 70%;
}

.message-bubble {
  padding: 12px 16px;
  border-radius: 12px;
  background: #f5f7fa;
  line-height: 1.6;
}

.message-item.user .message-bubble {
  background: linear-gradient(135deg, #667eea, #764ba2);
  color: #fff;
}

.message-bubble.error {
  background: #fef0f0;
  color: #f56c6c;
}

.message-bubble :deep(p) {
  margin: 0 0 8px;
}

.message-bubble :deep(p:last-child) {
  margin-bottom: 0;
}

.message-bubble :deep(code) {
  background: rgba(0,0,0,0.1);
  padding: 2px 6px;
  border-radius: 4px;
  font-family: 'Monaco', 'Menlo', monospace;
}

.message-bubble :deep(pre) {
  background: #1e1e1e;
  color: #d4d4d4;
  padding: 12px;
  border-radius: 8px;
  overflow-x: auto;
}

.message-time {
  font-size: 11px;
  color: #999;
  margin-top: 4px;
}

.message-item.user .message-time {
  text-align: right;
}

/* 打字指示器 */
.typing-indicator {
  display: flex;
  gap: 4px;
  padding: 4px 0;
}

.typing-indicator span {
  width: 8px;
  height: 8px;
  background: #999;
  border-radius: 50%;
  animation: typing 1.4s infinite;
}

.typing-indicator span:nth-child(2) {
  animation-delay: 0.2s;
}

.typing-indicator span:nth-child(3) {
  animation-delay: 0.4s;
}

@keyframes typing {
  0%, 60%, 100% { transform: translateY(0); opacity: 0.5; }
  30% { transform: translateY(-4px); opacity: 1; }
}

/* 推荐问题 */
.suggested-section {
  padding: 20px;
  text-align: center;
}

.suggested-section p {
  color: #999;
  font-size: 14px;
  margin-bottom: 12px;
}

.suggestion-list {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  justify-content: center;
}

/* 输入区域 */
.input-area {
  display: flex;
  gap: 12px;
  padding: 16px 20px;
  border-top: 1px solid #f0f0f0;
  background: #fff;
  flex-shrink: 0;
}

.input-area .el-input {
  flex: 1;
}

.input-area .el-button {
  height: auto;
  padding: 12px 24px;
}

/* 响应式 */
@media (max-width: 1200px) {
  .advisor-cards {
    grid-template-columns: repeat(2, 1fr);
  }
}

@media (max-width: 768px) {
  .sidebar {
    width: 260px;
  }
  
  .advisor-cards {
    grid-template-columns: 1fr;
  }
  
  .message-content {
    max-width: 85%;
  }
}
</style>
