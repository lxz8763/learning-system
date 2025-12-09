<template>
  <div class="code-highlight-block">
    <div class="code-header">
      <span class="language-tag">{{ displayLanguage }}</span>
      <el-button size="small" text @click="copyCode">
        <el-icon><CopyDocument /></el-icon>
        复制
      </el-button>
    </div>
    <pre class="code-content"><code ref="codeRef" :class="languageClass" v-html="highlightedCode"></code></pre>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { CopyDocument } from '@element-plus/icons-vue'
import hljs from 'highlight.js/lib/core'
import python from 'highlight.js/lib/languages/python'
import c from 'highlight.js/lib/languages/c'
import cpp from 'highlight.js/lib/languages/cpp'
import java from 'highlight.js/lib/languages/java'
import javascript from 'highlight.js/lib/languages/javascript'

// 注册语言
hljs.registerLanguage('python', python)
hljs.registerLanguage('c', c)
hljs.registerLanguage('cpp', cpp)
hljs.registerLanguage('java', java)
hljs.registerLanguage('javascript', javascript)

const props = defineProps({
  code: {
    type: String,
    required: true
  },
  language: {
    type: String,
    default: 'python'
  }
})

const codeRef = ref(null)

// 语言映射
const languageMap = {
  'python': 'Python',
  'c': 'C',
  'cpp': 'C++',
  'java': 'Java',
  'javascript': 'JavaScript',
  'js': 'JavaScript'
}

const displayLanguage = computed(() => languageMap[props.language] || props.language)

const languageClass = computed(() => `language-${props.language}`)

const highlightedCode = computed(() => {
  if (!props.code) return ''
  try {
    const result = hljs.highlight(props.code, { language: props.language })
    return result.value
  } catch {
    return props.code
  }
})

const copyCode = () => {
  navigator.clipboard.writeText(props.code)
  ElMessage.success('代码已复制到剪贴板')
}
</script>

<style lang="scss">
.code-highlight-block {
  border-radius: 8px;
  overflow: hidden;
  margin: 16px 0;
  background: #282c34;
  
  .code-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 8px 16px;
    background: #21252b;
    border-bottom: 1px solid #181a1f;
    
    .language-tag {
      font-size: 12px;
      color: #abb2bf;
      font-weight: 500;
    }
    
    .el-button {
      color: #abb2bf;
      
      &:hover {
        color: #61afef;
      }
    }
  }
  
  .code-content {
    margin: 0;
    padding: 16px;
    overflow-x: auto;
    font-family: 'Monaco', 'Menlo', 'Ubuntu Mono', 'Consolas', monospace;
    font-size: 14px;
    line-height: 1.6;
    background: #282c34;
    
    code {
      font-family: inherit;
      background: none !important;
      color: #abb2bf; // 默认文字颜色
    }
    
    // highlight.js 类直接应用
    .hljs { color: #abb2bf; background: #282c34; }
  }
}
</style>
