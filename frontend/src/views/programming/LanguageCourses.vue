<template>
  <div class="language-courses">
    <!-- 面包屑导航 -->
    <el-breadcrumb separator="/" class="breadcrumb">
      <el-breadcrumb-item :to="{ path: '/programming' }">编程学习</el-breadcrumb-item>
      <el-breadcrumb-item>{{ language?.name }}</el-breadcrumb-item>
    </el-breadcrumb>

    <!-- 语言信息头部 -->
    <div class="language-header" v-if="language" :style="{ '--theme-color': language.color }">
      <div class="header-content">
        <span class="lang-icon">{{ language.icon }}</span>
        <div class="lang-info">
          <h1>{{ language.name }}</h1>
          <p>{{ language.description }}</p>
          <div class="lang-meta">
            <el-tag :type="getDifficultyType(language.difficulty)">
              难度：{{ getDifficultyText(language.difficulty) }}
            </el-tag>
            <span class="course-count">{{ language.course_count }} 个课程</span>
          </div>
        </div>
      </div>
      <div class="progress-circle" v-if="language.user_progress > 0">
        <el-progress
          type="circle"
          :percentage="language.user_progress"
          :width="80"
          :color="language.color"
        />
      </div>
    </div>

    <!-- 课程列表 -->
    <div class="courses-section">
      <h2 class="section-title">📚 课程列表</h2>
      
      <div v-if="loading" class="loading-state">
        <el-icon class="is-loading"><Loading /></el-icon>
        <span>加载中...</span>
      </div>

      <div v-else-if="courses.length === 0" class="empty-state">
        <el-empty description="暂无课程" />
      </div>

      <div v-else class="courses-list">
        <div
          v-for="course in courses"
          :key="course.id"
          class="course-card"
          @click="goToCourse(course)"
        >
          <div class="course-level" :class="course.level">
            {{ course.level_name }}
          </div>
          <div class="course-content">
            <div class="course-header">
              <span class="course-icon">{{ course.icon }}</span>
              <h3>{{ course.title }}</h3>
            </div>
            <p class="course-description">{{ course.description }}</p>
            <div class="course-meta">
              <span class="lesson-count">
                <el-icon><Reading /></el-icon>
                {{ course.lesson_count }} 个章节
              </span>
              <div class="progress-info" v-if="course.user_progress > 0">
                <el-progress
                  :percentage="course.user_progress"
                  :stroke-width="4"
                  :show-text="false"
                  style="width: 100px"
                />
                <span>{{ course.user_progress }}%</span>
              </div>
              <el-button v-else type="primary" size="small" text>
                开始学习 <el-icon><Right /></el-icon>
              </el-button>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { Loading, Reading, Right } from '@element-plus/icons-vue'
import { programmingApi } from '@/api/programming'

const router = useRouter()
const route = useRoute()
const loading = ref(false)
const language = ref(null)
const courses = ref([])

const languageSlug = route.params.language

// 获取语言信息
const fetchLanguage = async () => {
  try {
    language.value = await programmingApi.getLanguage(languageSlug)
  } catch (error) {
    console.error('获取语言信息失败:', error)
  }
}

// 获取课程列表
const fetchCourses = async () => {
  loading.value = true
  try {
    courses.value = await programmingApi.getCourses(languageSlug)
  } catch (error) {
    console.error('获取课程列表失败:', error)
  } finally {
    loading.value = false
  }
}

// 跳转到课程
const goToCourse = (course) => {
  router.push(`/programming/${languageSlug}/course/${course.id}`)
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
  fetchLanguage()
  fetchCourses()
})
</script>

<style lang="scss" scoped>
.language-courses {
  padding: 20px;
  max-width: 1000px;
  margin: 0 auto;
}

.breadcrumb {
  margin-bottom: 20px;
}

.language-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 30px;
  background: linear-gradient(135deg, var(--theme-color) 0%, color-mix(in srgb, var(--theme-color) 70%, #000) 100%);
  border-radius: 16px;
  color: white;
  margin-bottom: 30px;
  
  .header-content {
    display: flex;
    align-items: center;
    gap: 20px;
  }
  
  .lang-icon {
    font-size: 64px;
    line-height: 1;
  }
  
  .lang-info {
    h1 {
      margin: 0 0 8px 0;
      font-size: 28px;
    }
    
    p {
      margin: 0 0 12px 0;
      opacity: 0.9;
      max-width: 500px;
    }
    
    .lang-meta {
      display: flex;
      align-items: center;
      gap: 12px;
      
      .course-count {
        font-size: 14px;
        opacity: 0.9;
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
}

.courses-list {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.course-card {
  display: flex;
  background: white;
  border-radius: 12px;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.3s ease;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  
  &:hover {
    transform: translateX(4px);
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.12);
  }
  
  .course-level {
    width: 80px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: bold;
    color: white;
    font-size: 14px;
    
    &.beginner {
      background: linear-gradient(135deg, #67c23a, #85ce61);
    }
    &.basic {
      background: linear-gradient(135deg, #409eff, #66b1ff);
    }
    &.advanced {
      background: linear-gradient(135deg, #e6a23c, #ebb563);
    }
    &.project {
      background: linear-gradient(135deg, #f56c6c, #f78989);
    }
  }
  
  .course-content {
    flex: 1;
    padding: 20px;
    
    .course-header {
      display: flex;
      align-items: center;
      gap: 12px;
      margin-bottom: 8px;
      
      .course-icon {
        font-size: 24px;
      }
      
      h3 {
        margin: 0;
        font-size: 18px;
        color: #303133;
      }
    }
    
    .course-description {
      color: #606266;
      font-size: 14px;
      margin: 0 0 12px 0;
    }
    
    .course-meta {
      display: flex;
      align-items: center;
      justify-content: space-between;
      
      .lesson-count {
        display: flex;
        align-items: center;
        gap: 4px;
        color: #909399;
        font-size: 14px;
      }
      
      .progress-info {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 12px;
        color: #909399;
      }
    }
  }
}
</style>
