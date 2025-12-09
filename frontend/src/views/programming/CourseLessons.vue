<template>
  <div class="course-lessons">
    <!-- 面包屑导航 -->
    <el-breadcrumb separator="/" class="breadcrumb">
      <el-breadcrumb-item :to="{ path: '/programming' }">编程学习</el-breadcrumb-item>
      <el-breadcrumb-item :to="{ path: `/programming/${languageSlug}` }">{{ languageName }}</el-breadcrumb-item>
      <el-breadcrumb-item>{{ course?.title }}</el-breadcrumb-item>
    </el-breadcrumb>

    <div class="main-content">
      <!-- 左侧：章节列表 -->
      <div class="lessons-sidebar">
        <div class="sidebar-header">
          <h3>{{ course?.title }}</h3>
          <div class="course-progress" v-if="course?.user_progress > 0">
            <el-progress :percentage="course.user_progress" :stroke-width="6" />
          </div>
        </div>
        
        <div class="lessons-list">
          <div
            v-for="(lesson, index) in lessons"
            :key="lesson.id"
            class="lesson-item"
            :class="{ 
              active: currentLesson?.id === lesson.id,
              completed: lesson.is_completed 
            }"
            @click="selectLesson(lesson)"
          >
            <div class="lesson-status">
              <el-icon v-if="lesson.is_completed" class="completed-icon"><CircleCheckFilled /></el-icon>
              <span v-else class="lesson-number">{{ index + 1 }}</span>
            </div>
            <div class="lesson-info">
              <span class="lesson-title">{{ lesson.title }}</span>
              <span class="lesson-time">{{ lesson.estimated_time }}分钟</span>
            </div>
          </div>
        </div>
      </div>

      <!-- 右侧：章节内容 -->
      <div class="lesson-content" v-if="currentLesson">
        <div class="content-header">
          <h1>{{ currentLesson.title }}</h1>
          <div class="header-actions">
            <el-button 
              v-if="!currentLesson.is_completed"
              type="success" 
              @click="markCompleted"
            >
              <el-icon><Check /></el-icon>
              标记完成
            </el-button>
            <el-tag v-else type="success">已完成</el-tag>
          </div>
        </div>

        <!-- 知识要点 -->
        <div class="key-points" v-if="currentLesson.key_points?.length">
          <h3>🎯 知识要点</h3>
          <ul>
            <li v-for="(point, i) in currentLesson.key_points" :key="i">{{ point }}</li>
          </ul>
        </div>

        <!-- 教学内容 -->
        <div class="markdown-content" v-html="renderedContent"></div>

        <!-- 示例代码 - 使用代码高亮组件 -->
        <div class="code-example" v-if="currentLesson.code_example">
          <h3>💻 示例代码</h3>
          <CodeHighlight 
            :code="currentLesson.code_example" 
            :language="codeLanguage"
          />
        </div>

        <!-- 练习题入口 -->
        <div class="exercises-section" v-if="exercises.length > 0">
          <h3>📝 练习题</h3>
          <p>完成本章节的练习来巩固所学知识</p>
          <el-button type="primary" @click="showExercises = true">
            开始练习 ({{ exercises.length }}题)
          </el-button>
        </div>

        <!-- 导航按钮 -->
        <div class="lesson-navigation">
          <el-button 
            v-if="prevLesson" 
            @click="selectLesson(prevLesson)"
          >
            <el-icon><ArrowLeft /></el-icon>
            上一章：{{ prevLesson.title }}
          </el-button>
          <div class="spacer"></div>
          <el-button 
            v-if="nextLesson" 
            type="primary"
            @click="selectLesson(nextLesson)"
          >
            下一章：{{ nextLesson.title }}
            <el-icon><ArrowRight /></el-icon>
          </el-button>
        </div>
      </div>

      <!-- 空状态 -->
      <div v-else class="empty-content">
        <el-empty description="请从左侧选择一个章节开始学习" />
      </div>
    </div>

    <!-- 练习题对话框 -->
    <el-dialog 
      v-model="showExercises" 
      title="📝 练习题" 
      width="700px"
      :close-on-click-modal="false"
    >
      <div class="exercise-container" v-if="currentExercise">
        <div class="exercise-progress">
          第 {{ currentExerciseIndex + 1 }} 题 / 共 {{ exercises.length }} 题
        </div>
        
        <div class="exercise-content">
          <h3>{{ currentExercise.title }}</h3>
          <p class="exercise-desc">{{ currentExercise.description }}</p>
          
          <!-- 选择题 -->
          <div v-if="currentExercise.type === 'choice'" class="choice-options">
            <div
              v-for="option in parsedOptions"
              :key="option.key"
              class="option-item"
              :class="{ 
                selected: userAnswer === option.key,
                correct: showResult && option.key === exerciseResult?.correct_answer,
                wrong: showResult && userAnswer === option.key && !exerciseResult?.is_correct
              }"
              @click="selectOption(option.key)"
            >
              <span class="option-key">{{ option.key }}</span>
              <span class="option-value">{{ option.value }}</span>
            </div>
          </div>
          
          <!-- 填空题 -->
          <div v-else-if="currentExercise.type === 'fill'" class="fill-input">
            <el-input 
              v-model="userAnswer" 
              placeholder="请输入答案"
              :disabled="showResult"
            />
          </div>
          
          <!-- 编程题 - 使用代码编辑器 -->
          <div v-else-if="currentExercise.type === 'code'" class="code-input">
            <!-- 测试用例提示 -->
            <div v-if="currentExercise.test_cases?.length" class="test-cases-hint">
              <div class="hint-header">📋 测试用例</div>
              <div v-for="(tc, idx) in currentExercise.test_cases.slice(0, 2)" :key="idx" class="test-case-item">
                <div><strong>输入：</strong><code>{{ tc.input || '(无)' }}</code></div>
                <div><strong>期望输出：</strong><code>{{ tc.expected || tc.expected_output }}</code></div>
              </div>
              <div v-if="currentExercise.test_cases.length > 2" class="more-cases">
                还有 {{ currentExercise.test_cases.length - 2 }} 个隐藏测试用例...
              </div>
            </div>
            
            <CodeEditor
              v-model="userAnswer"
              :language="codeLanguage"
              :readonly="showResult"
              :initial-code="currentExercise.initial_code || ''"
            />
            
            <!-- 提示信息 -->
            <div v-if="currentExercise.hint" class="code-hint">
              <el-icon><InfoFilled /></el-icon>
              <span>{{ currentExercise.hint }}</span>
            </div>
          </div>
        </div>
        
        <!-- 结果反馈 -->
        <div v-if="showResult" class="exercise-result" :class="exerciseResult?.is_correct ? 'correct' : 'wrong'">
          <div class="result-header">
            <el-icon v-if="exerciseResult?.is_correct"><CircleCheckFilled /></el-icon>
            <el-icon v-else><CircleCloseFilled /></el-icon>
            <span class="result-message">{{ exerciseResult?.message }}</span>
          </div>
          <div v-if="exerciseResult?.solution" class="result-solution">
            <strong>解析：</strong>{{ exerciseResult.solution }}
          </div>
        </div>
      </div>
      
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="showExercises = false">关闭</el-button>
          <el-button 
            v-if="!showResult"
            type="primary" 
            :disabled="!userAnswer"
            @click="submitAnswer"
          >
            提交答案
          </el-button>
          <el-button 
            v-else-if="currentExerciseIndex < exercises.length - 1"
            type="primary"
            @click="nextExercise"
          >
            下一题
          </el-button>
          <el-button 
            v-else
            type="success"
            @click="showExercises = false"
          >
            完成练习
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { 
  CircleCheckFilled, CircleCloseFilled, Check,
  ArrowLeft, ArrowRight, InfoFilled 
} from '@element-plus/icons-vue'
import { marked } from 'marked'
import { programmingApi } from '@/api/programming'
import { learningApi } from '@/api/learning'
import CodeHighlight from '@/components/CodeHighlight.vue'
import CodeEditor from '@/components/CodeEditor.vue'
import hljs from 'highlight.js/lib/core'
import python from 'highlight.js/lib/languages/python'
import c from 'highlight.js/lib/languages/c'
import cpp from 'highlight.js/lib/languages/cpp'
import java from 'highlight.js/lib/languages/java'

// 注册语言
hljs.registerLanguage('python', python)
hljs.registerLanguage('c', c)
hljs.registerLanguage('cpp', cpp)
hljs.registerLanguage('java', java)

// 配置marked使用highlight.js
marked.setOptions({
  highlight: function(code, lang) {
    if (lang && hljs.getLanguage(lang)) {
      try {
        return hljs.highlight(code, { language: lang }).value
      } catch (e) {}
    }
    return code
  }
})

const route = useRoute()
const languageSlug = route.params.language
const courseId = route.params.courseId

const course = ref(null)
const lessons = ref([])
const currentLesson = ref(null)
const exercises = ref([])
const languageName = ref('')

// 练习题状态
const showExercises = ref(false)
const currentExerciseIndex = ref(0)
const userAnswer = ref('')
const showResult = ref(false)
const exerciseResult = ref(null)

// 计算属性
const currentExercise = computed(() => exercises.value[currentExerciseIndex.value])

// 解析选项格式 - 支持字符串数组和对象数组
const parsedOptions = computed(() => {
  if (!currentExercise.value?.options) return []
  return currentExercise.value.options.map(opt => {
    if (typeof opt === 'string') {
      // 字符串格式: "A. 选项内容"
      const match = opt.match(/^([A-Z])\.?\s*(.+)$/)
      if (match) {
        return { key: match[1], value: match[2] }
      }
      return { key: opt[0], value: opt }
    }
    // 对象格式: {key: 'A', value: '选项内容'}
    return opt
  })
})

const currentLessonIndex = computed(() => {
  return lessons.value.findIndex(l => l.id === currentLesson.value?.id)
})

const prevLesson = computed(() => {
  const index = currentLessonIndex.value
  return index > 0 ? lessons.value[index - 1] : null
})

const nextLesson = computed(() => {
  const index = currentLessonIndex.value
  return index < lessons.value.length - 1 ? lessons.value[index + 1] : null
})

// 根据语言slug获取代码高亮语言
const codeLanguage = computed(() => {
  const langMap = {
    'python': 'python',
    'c': 'c',
    'cpp': 'cpp',
    'java': 'java'
  }
  return langMap[languageSlug] || 'python'
})

const renderedContent = computed(() => {
  if (!currentLesson.value?.content) return ''
  return marked(currentLesson.value.content)
})

// 获取课程信息
const fetchCourse = async () => {
  try {
    course.value = await programmingApi.getCourse(courseId)
  } catch (error) {
    console.error('获取课程信息失败:', error)
  }
}

// 获取语言信息
const fetchLanguage = async () => {
  try {
    const lang = await programmingApi.getLanguage(languageSlug)
    languageName.value = lang.name
  } catch (error) {
    console.error('获取语言信息失败:', error)
  }
}

// 获取章节列表
const fetchLessons = async () => {
  try {
    lessons.value = await programmingApi.getLessons(courseId)
    // 默认选中第一个章节
    if (lessons.value.length > 0) {
      selectLesson(lessons.value[0])
    }
  } catch (error) {
    console.error('获取章节列表失败:', error)
  }
}

// 选择章节
const selectLesson = async (lesson) => {
  try {
    currentLesson.value = await programmingApi.getLesson(lesson.id)
    // 获取练习题
    exercises.value = await programmingApi.getExercises(lesson.id)
    // 更新进度
    await programmingApi.updateProgress(lesson.id, false)
  } catch (error) {
    console.error('获取章节详情失败:', error)
  }
}

// 标记完成
const markCompleted = async () => {
  try {
    await programmingApi.updateProgress(currentLesson.value.id, true)
    currentLesson.value.is_completed = true
    // 更新列表中的状态
    const index = lessons.value.findIndex(l => l.id === currentLesson.value.id)
    if (index >= 0) {
      lessons.value[index].is_completed = true
    }
    ElMessage.success('已标记为完成！')
    // 刷新课程进度
    fetchCourse()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

// 选择选项
const selectOption = (key) => {
  if (!showResult.value) {
    userAnswer.value = key
  }
}

// 提交答案
const submitAnswer = async () => {
  try {
    exerciseResult.value = await programmingApi.submitExercise(
      currentExercise.value.id, 
      userAnswer.value
    )
    showResult.value = true
  } catch (error) {
    ElMessage.error('提交失败')
  }
}

// 下一题
const nextExercise = () => {
  currentExerciseIndex.value++
  userAnswer.value = ''
  showResult.value = false
  exerciseResult.value = null
}

// 监听练习题对话框关闭，重置状态
watch(showExercises, (val) => {
  if (!val) {
    currentExerciseIndex.value = 0
    userAnswer.value = ''
    showResult.value = false
    exerciseResult.value = null
  }
})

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

onMounted(() => {
  fetchLanguage()
  fetchCourse()
  fetchLessons()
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

<style lang="scss" scoped>
.course-lessons {
  padding: 20px;
  height: calc(100vh - 100px);
  display: flex;
  flex-direction: column;
}

.breadcrumb {
  margin-bottom: 16px;
}

.main-content {
  display: flex;
  gap: 20px;
  flex: 1;
  overflow: hidden;
}

.lessons-sidebar {
  width: 280px;
  background: white;
  border-radius: 12px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  
  .sidebar-header {
    padding: 20px;
    border-bottom: 1px solid #ebeef5;
    
    h3 {
      margin: 0 0 12px 0;
      font-size: 16px;
      color: #303133;
    }
  }
  
  .lessons-list {
    flex: 1;
    overflow-y: auto;
    
    .lesson-item {
      display: flex;
      align-items: center;
      padding: 12px 20px;
      cursor: pointer;
      transition: all 0.2s;
      border-left: 3px solid transparent;
      
      &:hover {
        background: #f5f7fa;
      }
      
      &.active {
        background: #ecf5ff;
        border-left-color: #409eff;
      }
      
      &.completed {
        .lesson-title {
          color: #67c23a;
        }
      }
      
      .lesson-status {
        width: 24px;
        height: 24px;
        border-radius: 50%;
        background: #f0f2f5;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-right: 12px;
        
        .lesson-number {
          font-size: 12px;
          color: #909399;
        }
        
        .completed-icon {
          color: #67c23a;
          font-size: 24px;
        }
      }
      
      .lesson-info {
        flex: 1;
        min-width: 0;
        
        .lesson-title {
          display: block;
          font-size: 14px;
          color: #303133;
          margin-bottom: 2px;
          overflow: hidden;
          text-overflow: ellipsis;
          white-space: nowrap;
        }
        
        .lesson-time {
          font-size: 12px;
          color: #909399;
        }
      }
    }
  }
}

.lesson-content {
  flex: 1;
  background: white;
  border-radius: 12px;
  padding: 30px;
  overflow-y: auto;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  
  .content-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 24px;
    
    h1 {
      margin: 0;
      font-size: 24px;
      color: #303133;
    }
  }
  
  .key-points {
    background: #f0f9eb;
    border-radius: 8px;
    padding: 16px 20px;
    margin-bottom: 24px;
    
    h3 {
      margin: 0 0 12px 0;
      font-size: 16px;
      color: #67c23a;
    }
    
    ul {
      margin: 0;
      padding-left: 20px;
      
      li {
        color: #606266;
        line-height: 1.8;
      }
    }
  }
  
  .markdown-content {
    line-height: 1.8;
    color: #303133;
    
    :deep(h1), :deep(h2), :deep(h3) {
      margin-top: 24px;
      margin-bottom: 12px;
    }
    
    :deep(code) {
      background: #f5f7fa;
      padding: 2px 6px;
      border-radius: 4px;
      font-family: 'Monaco', 'Menlo', monospace;
      font-size: 0.9em;
      color: #e83e8c;
    }
    
    :deep(pre) {
      background: #282c34;
      padding: 16px;
      border-radius: 8px;
      overflow-x: auto;
      margin: 16px 0;
      
      code {
        background: none;
        padding: 0;
        color: #abb2bf !important;
        font-size: 14px;
        line-height: 1.6;
        
        // highlight.js 语法高亮颜色
        .hljs-keyword { color: #c678dd !important; }
        .hljs-string { color: #98c379 !important; }
        .hljs-number { color: #d19a66 !important; }
        .hljs-function { color: #61afef !important; }
        .hljs-title { color: #61afef !important; }
        .hljs-params { color: #abb2bf !important; }
        .hljs-comment { color: #5c6370 !important; font-style: italic; }
        .hljs-built_in { color: #e6c07b !important; }
        .hljs-type { color: #e6c07b !important; }
        .hljs-meta { color: #e06c75 !important; }
        .hljs-attr { color: #d19a66 !important; }
        .hljs-variable { color: #e06c75 !important; }
        .hljs-property { color: #e06c75 !important; }
        .hljs-operator { color: #56b6c2 !important; }
        .hljs-literal { color: #56b6c2 !important; }
        .hljs-punctuation { color: #abb2bf !important; }
      }
    }
    
    :deep(table) {
      width: 100%;
      border-collapse: collapse;
      margin: 16px 0;
      
      th, td {
        border: 1px solid #ebeef5;
        padding: 8px 12px;
        text-align: left;
      }
      
      th {
        background: #f5f7fa;
      }
    }
  }
  
  .code-example {
    margin-top: 24px;
    
    h3 {
      margin: 0 0 12px 0;
      font-size: 16px;
      color: #303133;
    }
  }
  
  .exercises-section {
    margin-top: 32px;
    padding: 24px;
    background: #fdf6ec;
    border-radius: 12px;
    
    h3 {
      margin: 0 0 8px 0;
      color: #e6a23c;
    }
    
    p {
      margin: 0 0 16px 0;
      color: #606266;
    }
  }
  
  .lesson-navigation {
    display: flex;
    margin-top: 40px;
    padding-top: 20px;
    border-top: 1px solid #ebeef5;
    
    .spacer {
      flex: 1;
    }
  }
}

.empty-content {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  background: white;
  border-radius: 12px;
}

// 练习题对话框样式
.exercise-container {
  .exercise-progress {
    text-align: center;
    color: #909399;
    margin-bottom: 20px;
  }
  
  .exercise-content {
    h3 {
      margin: 0 0 12px 0;
      color: #303133;
    }
    
    .exercise-desc {
      color: #606266;
      margin-bottom: 20px;
    }
  }
  
  .choice-options {
    .option-item {
      display: flex;
      align-items: center;
      padding: 12px 16px;
      border: 2px solid #ebeef5;
      border-radius: 8px;
      margin-bottom: 12px;
      cursor: pointer;
      transition: all 0.2s;
      
      &:hover {
        border-color: #409eff;
      }
      
      &.selected {
        border-color: #409eff;
        background: #ecf5ff;
      }
      
      &.correct {
        border-color: #67c23a;
        background: #f0f9eb;
      }
      
      &.wrong {
        border-color: #f56c6c;
        background: #fef0f0;
      }
      
      .option-key {
        width: 28px;
        height: 28px;
        border-radius: 50%;
        background: #f0f2f5;
        display: flex;
        align-items: center;
        justify-content: center;
        margin-right: 12px;
        font-weight: bold;
        color: #606266;
      }
    }
  }
  
  .fill-input, .code-input {
    margin-top: 16px;
  }
  
  // 测试用例展示
  .test-cases-hint {
    background: #f8f9fa;
    border: 1px solid #e4e7ed;
    border-radius: 8px;
    padding: 12px 16px;
    margin-bottom: 12px;
    
    .hint-header {
      font-weight: bold;
      color: #303133;
      margin-bottom: 8px;
    }
    
    .test-case-item {
      background: white;
      padding: 8px 12px;
      border-radius: 4px;
      margin-bottom: 8px;
      font-size: 13px;
      
      code {
        background: #f0f2f5;
        padding: 2px 6px;
        border-radius: 3px;
        font-family: 'Fira Code', Consolas, monospace;
      }
    }
    
    .more-cases {
      color: #909399;
      font-size: 12px;
      font-style: italic;
    }
  }
  
  .code-hint {
    display: flex;
    align-items: center;
    gap: 6px;
    margin-top: 8px;
    padding: 8px 12px;
    background: #fdf6ec;
    border-radius: 4px;
    color: #e6a23c;
    font-size: 13px;
  }
  
  .exercise-result {
    margin-top: 20px;
    padding: 16px;
    border-radius: 8px;
    
    &.correct {
      background: #f0f9eb;
      
      .result-header {
        color: #67c23a;
      }
    }
    
    &.wrong {
      background: #fef0f0;
      
      .result-header {
        color: #f56c6c;
      }
    }
    
    .result-header {
      display: flex;
      align-items: flex-start;
      gap: 8px;
      font-weight: bold;
      margin-bottom: 8px;
      
      .result-message {
        white-space: pre-wrap;
        font-family: 'Fira Code', Consolas, monospace;
        font-size: 13px;
      }
    }
    
    .result-solution {
      color: #606266;
      font-size: 14px;
    }
  }
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 12px;
}
</style>
