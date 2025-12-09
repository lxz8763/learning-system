<template>
  <div class="code-editor">
    <div class="editor-header">
      <div class="language-info">
        <el-icon><Edit /></el-icon>
        <span>{{ displayLanguage }}</span>
      </div>
      <div class="editor-actions">
        <el-button size="small" text @click="resetCode" title="重置代码">
          <el-icon><RefreshRight /></el-icon>
        </el-button>
        <el-button size="small" text @click="copyCode" title="复制代码">
          <el-icon><CopyDocument /></el-icon>
        </el-button>
      </div>
    </div>
    
    <!-- 使用简单的 textarea 作为编辑器 -->
    <div class="editor-container">
      <div class="line-numbers" ref="lineNumbersRef">
        <div v-for="n in lineCount" :key="n" class="line-number">{{ n }}</div>
      </div>
      <textarea
        ref="textareaRef"
        v-model="code"
        class="code-textarea"
        :readonly="readonly"
        spellcheck="false"
        @input="updateLineCount"
        @keydown="handleKeydown"
        @scroll="syncScroll"
        placeholder="在此输入代码..."
      ></textarea>
    </div>
    
    <div class="editor-footer" v-if="showRunButton">
      <el-button type="primary" @click="runCode" :loading="running">
        <el-icon><CaretRight /></el-icon>
        {{ running ? '运行中...' : '运行代码' }}
      </el-button>
      <span class="run-hint success" v-if="executionTime">
        ⏱️ 执行耗时: {{ executionTime.toFixed(3) }}s
      </span>
    </div>
    
    <!-- 输出面板 -->
    <div class="output-panel" v-if="output !== null">
      <div class="output-header">
        <span>{{ hasError ? '❌ 错误信息' : '✅ 输出结果' }}</span>
        <el-button size="small" text @click="clearOutput">
          <el-icon><Close /></el-icon>
        </el-button>
      </div>
      <pre class="output-content" :class="{ error: hasError }">{{ output }}</pre>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, watch, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { Edit, RefreshRight, CopyDocument, CaretRight, Close } from '@element-plus/icons-vue'
import { programmingApi } from '@/api/programming'

const props = defineProps({
  modelValue: {
    type: String,
    default: ''
  },
  language: {
    type: String,
    default: 'python'
  },
  readonly: {
    type: Boolean,
    default: false
  },
  showRunButton: {
    type: Boolean,
    default: false
  },
  initialCode: {
    type: String,
    default: ''
  }
})

const emit = defineEmits(['update:modelValue', 'run', 'output'])

// 响应式数据
const code = ref(props.modelValue || props.initialCode || '')
const textareaRef = ref(null)
const lineNumbersRef = ref(null)
const lineCount = ref(1)
const running = ref(false)
const output = ref(null)
const hasError = ref(false)
const executionTime = ref(null)

// 计算语言显示名称
const displayLanguage = computed(() => {
  const names = {
    python: 'Python',
    java: 'Java',
    c: 'C',
    cpp: 'C++',
    javascript: 'JavaScript',
    js: 'JavaScript'
  }
  return names[props.language] || props.language
})

// 更新行数
const updateLineCount = () => {
  const lines = code.value.split('\n').length
  lineCount.value = Math.max(lines, 1)
  emit('update:modelValue', code.value)
}

// 同步滚动
const syncScroll = (e) => {
  if (lineNumbersRef.value) {
    lineNumbersRef.value.scrollTop = e.target.scrollTop
  }
}

// 处理键盘事件
const handleKeydown = (e) => {
  // Tab 键插入空格
  if (e.key === 'Tab') {
    e.preventDefault()
    const start = e.target.selectionStart
    const end = e.target.selectionEnd
    const spaces = '    '
    code.value = code.value.substring(0, start) + spaces + code.value.substring(end)
    nextTick(() => {
      e.target.selectionStart = e.target.selectionEnd = start + spaces.length
    })
  }
  
  // Ctrl/Cmd + Enter 运行代码
  if ((e.ctrlKey || e.metaKey) && e.key === 'Enter' && props.showRunButton) {
    e.preventDefault()
    runCode()
  }
}

// 复制代码
const copyCode = async () => {
  try {
    await navigator.clipboard.writeText(code.value)
    ElMessage.success('代码已复制')
  } catch (err) {
    ElMessage.error('复制失败')
  }
}

// 重置代码
const resetCode = () => {
  code.value = props.initialCode || props.modelValue || ''
  updateLineCount()
  clearOutput()
  ElMessage.info('代码已重置')
}

// 清除输出
const clearOutput = () => {
  output.value = null
  hasError.value = false
  executionTime.value = null
}

// 运行代码
const runCode = async () => {
  if (!code.value.trim()) {
    ElMessage.warning('请输入代码')
    return
  }
  
  running.value = true
  clearOutput()
  
  try {
    const result = await programmingApi.runCode(code.value, props.language)
    
    if (result.success) {
      output.value = result.output || '(无输出)'
      hasError.value = false
    } else {
      output.value = result.error || '运行出错'
      hasError.value = true
    }
    
    executionTime.value = result.execution_time
    
    // 触发事件，传递代码和结果
    emit('run', { code: code.value, result })
    emit('output', result)
    
  } catch (error) {
    output.value = error.message || '运行失败，请稀后重试'
    hasError.value = true
    ElMessage.error('代码运行失败')
  } finally {
    running.value = false
  }
}

// 监听 props 变化
watch(() => props.modelValue, (newVal) => {
  if (newVal !== code.value) {
    code.value = newVal
    updateLineCount()
  }
})

watch(() => props.initialCode, (newVal) => {
  if (newVal && !code.value) {
    code.value = newVal
    updateLineCount()
  }
})

// 初始化
onMounted(() => {
  updateLineCount()
})

// 暴露方法
defineExpose({
  getContent: () => code.value,
  setContent: (newCode) => {
    code.value = newCode
    updateLineCount()
  },
  runCode,
  clearOutput
})
</script>

<style lang="scss" scoped>
.code-editor {
  border-radius: 8px;
  overflow: hidden;
  background: #282c34;
  font-family: 'Fira Code', 'Monaco', 'Consolas', monospace;
}

.editor-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 8px 16px;
  background: #21252b;
  border-bottom: 1px solid #181a1f;
  
  .language-info {
    display: flex;
    align-items: center;
    gap: 8px;
    color: #abb2bf;
    font-size: 13px;
    
    .el-icon {
      color: #61afef;
    }
  }
  
  .editor-actions {
    display: flex;
    gap: 4px;
    
    .el-button {
      color: #abb2bf;
      
      &:hover {
        color: #61afef;
        background: rgba(97, 175, 239, 0.1);
      }
    }
  }
}

.editor-container {
  display: flex;
  min-height: 200px;
  max-height: 400px;
  overflow: hidden;
  
  .line-numbers {
    flex-shrink: 0;
    width: 50px;
    padding: 12px 0;
    background: #21252b;
    color: #636d83;
    text-align: right;
    font-size: 14px;
    line-height: 1.6;
    overflow: hidden;
    user-select: none;
    
    .line-number {
      padding-right: 12px;
      height: 22.4px;
    }
  }
  
  .code-textarea {
    flex: 1;
    padding: 12px 16px;
    background: #282c34;
    color: #abb2bf;
    border: none;
    outline: none;
    resize: none;
    font-family: inherit;
    font-size: 14px;
    line-height: 1.6;
    tab-size: 4;
    overflow: auto;
    
    &::placeholder {
      color: #5c6370;
    }
    
    &::-webkit-scrollbar {
      width: 8px;
      height: 8px;
    }
    
    &::-webkit-scrollbar-track {
      background: #21252b;
    }
    
    &::-webkit-scrollbar-thumb {
      background: #4b5263;
      border-radius: 4px;
      
      &:hover {
        background: #5c6370;
      }
    }
  }
}

.editor-footer {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 12px 16px;
  background: #21252b;
  border-top: 1px solid #181a1f;
  
  .el-button {
    .el-icon {
      margin-right: 4px;
    }
  }
  
  .run-hint {
    font-size: 12px;
    
    &.success {
      color: #98c379;
    }
    
    &.warning {
      color: #e5c07b;
    }
  }
}

.output-panel {
  border-top: 1px solid #181a1f;
  
  .output-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 16px;
    background: #21252b;
    color: #abb2bf;
    font-size: 13px;
    
    .el-button {
      color: #abb2bf;
      
      &:hover {
        color: #e06c75;
      }
    }
  }
  
  .output-content {
    margin: 0;
    padding: 12px 16px;
    background: #1e2127;
    color: #98c379;
    font-size: 13px;
    line-height: 1.6;
    max-height: 200px;
    overflow: auto;
    white-space: pre-wrap;
    word-break: break-all;
    
    &.error {
      color: #e06c75;
    }
    
    &::-webkit-scrollbar {
      width: 8px;
    }
    
    &::-webkit-scrollbar-track {
      background: #21252b;
    }
    
    &::-webkit-scrollbar-thumb {
      background: #4b5263;
      border-radius: 4px;
    }
  }
}
</style>
