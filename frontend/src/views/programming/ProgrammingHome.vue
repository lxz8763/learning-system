<template>
  <div class="programming-home">
    <!-- 页面头部 -->
    <div class="page-header">
      <div class="header-left">
        <h1>💻 编程学习</h1>
        <p class="subtitle">选择一门编程语言，开启你的编程之旅</p>
      </div>
      <div class="header-right">
        <div class="header-stats" v-if="stats">
          <div class="stat-item">
            <span class="stat-value">{{ stats.languages_learning }}</span>
            <span class="stat-label">学习中的语言</span>
          </div>
          <div class="stat-item">
            <span class="stat-value">{{ stats.lessons_completed }}</span>
            <span class="stat-label">已完成章节</span>
          </div>
          <div class="stat-item">
            <span class="stat-value">{{ stats.exercises_correct }}</span>
            <span class="stat-label">正确练习</span>
          </div>
        </div>
        <el-button class="playground-btn" @click="goToPlayground">
          <el-icon><VideoPlay /></el-icon>
          代码练习场
        </el-button>
      </div>
    </div>

    <!-- 语言列表 -->
    <div class="languages-section">
      <h2 class="section-title">📚 选择编程语言</h2>
      
      <div v-if="loading" class="loading-state">
        <el-icon class="is-loading"><Loading /></el-icon>
        <span>加载中...</span>
      </div>

      <div v-else class="languages-grid">
        <div
          v-for="lang in languages"
          :key="lang.id"
          class="language-card"
          :style="{ '--theme-color': lang.color }"
          @click="goToLanguage(lang)"
        >
          <div class="card-header">
            <span class="lang-icon">{{ lang.icon }}</span>
            <div class="lang-info">
              <h3>{{ lang.name }}</h3>
              <div class="lang-meta">
                <span class="course-count">{{ lang.course_count }} 个课程</span>
                <el-tag 
                  :type="getDifficultyType(lang.difficulty)" 
                  size="small"
                >
                  {{ getDifficultyText(lang.difficulty) }}
                </el-tag>
              </div>
            </div>
          </div>
          
          <p class="lang-description">{{ lang.description }}</p>
          
          <div class="card-footer">
            <div class="progress-info" v-if="lang.user_progress > 0">
              <el-progress 
                :percentage="lang.user_progress" 
                :color="lang.color"
                :stroke-width="6"
              />
              <span class="progress-text">已完成 {{ lang.user_progress }}%</span>
            </div>
            <div v-else class="start-hint">
              <el-icon><Right /></el-icon>
              <span>开始学习</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 学习提示 -->
    <div class="tips-section">
      <h2 class="section-title">💡 学习建议</h2>
      <div class="tips-grid">
        <div class="tip-card">
          <div class="tip-icon">🎯</div>
          <h4>从 Python 开始</h4>
          <p>Python 语法简洁，适合初学者入门，是学习编程的最佳选择。</p>
        </div>
        <div class="tip-card">
          <div class="tip-icon">📝</div>
          <h4>边学边练</h4>
          <p>每学完一个章节，一定要完成相应的练习题来巩固知识。</p>
        </div>
        <div class="tip-card">
          <div class="tip-icon">🔄</div>
          <h4>循序渐进</h4>
          <p>按照课程顺序学习，不要跳过基础章节直接学习进阶内容。</p>
        </div>
        <div class="tip-card">
          <div class="tip-icon">💪</div>
          <h4>坚持每天学习</h4>
          <p>每天学习30分钟比周末突击8小时效果更好。</p>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Loading, Right, VideoPlay } from '@element-plus/icons-vue'
import { programmingApi } from '@/api/programming'

const router = useRouter()
const loading = ref(false)
const languages = ref([])
const stats = ref(null)

// 获取语言列表
const fetchLanguages = async () => {
  loading.value = true
  try {
    languages.value = await programmingApi.getLanguages()
  } catch (error) {
    console.error('获取语言列表失败:', error)
  } finally {
    loading.value = false
  }
}

// 获取学习统计
const fetchStats = async () => {
  try {
    stats.value = await programmingApi.getProgressStats()
  } catch (error) {
    console.error('获取统计失败:', error)
  }
}

// 跳转到语言课程页面
const goToLanguage = (lang) => {
  router.push(`/programming/${lang.slug}`)
}

// 跳转到代码练习场
const goToPlayground = () => {
  router.push('/programming/playground')
}

// 获取难度类型
const getDifficultyType = (difficulty) => {
  if (difficulty <= 2) return 'success'
  if (difficulty <= 3) return 'warning'
  return 'danger'
}

// 获取难度文本
const getDifficultyText = (difficulty) => {
  const texts = ['', '简单', '较易', '中等', '较难', '困难']
  return texts[difficulty] || '未知'
}

onMounted(() => {
  fetchLanguages()
  fetchStats()
})
</script>

<style lang="scss" scoped>
.programming-home {
  padding: 20px;
  max-width: 1200px;
  margin: 0 auto;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  padding: 24px 30px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 16px;
  color: white;
  
  .header-left {
    h1 {
      margin: 0 0 8px 0;
      font-size: 28px;
    }
    
    .subtitle {
      margin: 0;
      opacity: 0.9;
      font-size: 14px;
    }
  }
  
  .header-right {
    display: flex;
    align-items: center;
    gap: 30px;
    
    .header-stats {
      display: flex;
      gap: 24px;
      
      .stat-item {
        text-align: center;
        padding: 0 12px;
        border-right: 1px solid rgba(255, 255, 255, 0.2);
        
        &:last-child {
          border-right: none;
        }
        
        .stat-value {
          display: block;
          font-size: 24px;
          font-weight: bold;
        }
        
        .stat-label {
          font-size: 12px;
          opacity: 0.85;
        }
      }
    }
    
    .playground-btn {
      background: rgba(255, 255, 255, 0.2);
      border: 1px solid rgba(255, 255, 255, 0.4);
      color: white;
      font-weight: 500;
      padding: 10px 20px;
      
      &:hover {
        background: rgba(255, 255, 255, 0.3);
        border-color: rgba(255, 255, 255, 0.6);
      }
      
      .el-icon {
        margin-right: 6px;
      }
    }
  }
}

.section-title {
  font-size: 20px;
  margin-bottom: 20px;
  color: #303133;
}

.loading-state {
  text-align: center;
  padding: 60px;
  color: #909399;
  
  .el-icon {
    font-size: 32px;
    margin-bottom: 10px;
  }
}

.languages-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
  margin-bottom: 40px;
}

.language-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  cursor: pointer;
  transition: all 0.3s ease;
  border: 2px solid transparent;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  
  &:hover {
    transform: translateY(-4px);
    border-color: var(--theme-color);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
  }
  
  .card-header {
    display: flex;
    align-items: center;
    gap: 16px;
    margin-bottom: 16px;
    
    .lang-icon {
      font-size: 48px;
      line-height: 1;
    }
    
    .lang-info {
      h3 {
        margin: 0 0 6px 0;
        font-size: 18px;
        color: #303133;
      }
      
      .lang-meta {
        display: flex;
        align-items: center;
        gap: 8px;
        
        .course-count {
          font-size: 12px;
          color: #909399;
        }
      }
    }
  }
  
  .lang-description {
    color: #606266;
    font-size: 14px;
    line-height: 1.6;
    margin-bottom: 16px;
    display: -webkit-box;
    -webkit-line-clamp: 3;
    -webkit-box-orient: vertical;
    overflow: hidden;
  }
  
  .card-footer {
    .progress-info {
      .progress-text {
        display: block;
        text-align: right;
        font-size: 12px;
        color: #909399;
        margin-top: 4px;
      }
    }
    
    .start-hint {
      display: flex;
      align-items: center;
      justify-content: flex-end;
      gap: 4px;
      color: var(--theme-color);
      font-size: 14px;
      font-weight: 500;
    }
  }
}

.tips-section {
  margin-top: 40px;
}

.tips-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr));
  gap: 16px;
}

.tip-card {
  background: #f5f7fa;
  border-radius: 12px;
  padding: 20px;
  
  .tip-icon {
    font-size: 32px;
    margin-bottom: 12px;
  }
  
  h4 {
    margin: 0 0 8px 0;
    color: #303133;
    font-size: 16px;
  }
  
  p {
    margin: 0;
    color: #606266;
    font-size: 14px;
    line-height: 1.6;
  }
}

@media (max-width: 768px) {
  .page-header {
    flex-direction: column;
    text-align: center;
    
    .header-stats {
      margin-top: 20px;
    }
  }
}
</style>
