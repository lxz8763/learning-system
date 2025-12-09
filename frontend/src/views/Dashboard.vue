<template>
  <div class="dashboard">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-row">
      <el-col :span="8">
        <div class="stat-card" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%)">
          <div class="stat-icon">📖</div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.total_words_learned }}</div>
            <div class="stat-label">已学单词</div>
          </div>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="stat-card" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%)">
          <div class="stat-icon">🔥</div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.streak_days }}</div>
            <div class="stat-label">连续打卡</div>
          </div>
        </div>
      </el-col>
      <el-col :span="8">
        <div class="stat-card" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)">
          <div class="stat-icon">⏱️</div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.total_study_duration }}</div>
            <div class="stat-label">学习时长(分)</div>
          </div>
        </div>
      </el-col>
    </el-row>
    
    <!-- 今日计划区域 -->
    <el-row :gutter="20" class="main-section">
      <!-- 今日学习计划 -->
      <el-col :span="10">
        <div class="card highlight-card">
          <div class="card-header">
            <h3>📅 今日学习计划</h3>
            <el-button type="primary" size="small" @click="handleCheckIn" :disabled="dailyTask?.is_checked_in">
              {{ dailyTask?.is_checked_in ? '已打卡 ✓' : '打卡' }}
            </el-button>
          </div>
          
          <div class="task-progress">
            <div class="progress-item">
              <span class="progress-label">📖 单词学习</span>
              <el-progress 
                :percentage="taskProgress.words" 
                :stroke-width="20"
                :status="taskProgress.words >= 100 ? 'success' : undefined"
                :format="() => `${dailyTask?.completed_words || 0}/${dailyTask?.planned_words || 20}`"
              />
            </div>
            <div class="progress-item">
              <span class="progress-label">🔄 单词复习</span>
              <el-progress 
                :percentage="taskProgress.review" 
                :stroke-width="20"
                :status="taskProgress.review >= 100 ? 'success' : undefined"
                :format="() => `${dailyTask?.completed_review || 0}/${dailyTask?.planned_review || 10}`"
              />
            </div>
            <div class="progress-item">
              <span class="progress-label">⏱️ 学习时长</span>
              <el-progress 
                :percentage="taskProgress.duration" 
                :stroke-width="20"
                :status="taskProgress.duration >= 100 ? 'success' : undefined"
                color="#4facfe"
                :format="() => `${dailyTask?.study_duration || 0}/60 分钟`"
              />
            </div>
          </div>
          
          <div class="action-buttons">
            <el-button type="primary" size="large" @click="router.push('/words/learn')">
              <el-icon><Reading /></el-icon> 学习单词
            </el-button>
            <el-button type="success" size="large" @click="router.push('/review')">
              <el-icon><Refresh /></el-icon> 复习单词
            </el-button>
          </div>
        </div>
      </el-col>
      
      <!-- 今日待办计划 -->
      <el-col :span="7">
        <div class="card highlight-card">
          <div class="card-header">
            <h3>📝 今日计划</h3>
            <el-button text type="primary" @click="router.push('/todo')">查看全部</el-button>
          </div>
          
          <div class="todo-input">
            <el-input 
              v-model="newTodo" 
              placeholder="添加新任务..." 
              @keyup.enter="addTodo"
            >
              <template #append>
                <el-button @click="addTodo">添加</el-button>
              </template>
            </el-input>
          </div>
          
          <div class="todo-list">
            <div 
              v-for="todo in todos.slice(0, 5)" 
              :key="todo.id" 
              class="todo-item"
              :class="{ completed: todo.is_completed }"
            >
              <el-checkbox 
                :model-value="todo.is_completed"
                @change="(val) => toggleTodo(todo.id, val)"
              />
              <span class="todo-content">{{ todo.content }}</span>
            </div>
            <el-empty v-if="todos.length === 0" description="暂无待办事项" :image-size="80" />
          </div>
        </div>
      </el-col>
      
      <!-- 今日推荐 -->
      <el-col :span="7">
        <div class="card highlight-card">
          <div class="card-header">
            <h3>🌟 今日推荐</h3>
          </div>
          
          <div class="recommend-list">
            <div class="recommend-item" @click="router.push('/listening')">
              <div class="recommend-icon" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%)">🎧</div>
              <div class="recommend-info">
                <div class="recommend-title">听力练习</div>
                <div class="recommend-desc">提升英语听力水平</div>
              </div>
              <el-icon class="recommend-arrow"><ArrowRight /></el-icon>
            </div>
            
            <div class="recommend-item" @click="router.push('/reading')">
              <div class="recommend-icon" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%)">📰</div>
              <div class="recommend-info">
                <div class="recommend-title">阅读训练</div>
                <div class="recommend-desc">阅读英文文章，扩展词汇</div>
              </div>
              <el-icon class="recommend-arrow"><ArrowRight /></el-icon>
            </div>
            
            <div class="recommend-item" @click="router.push('/programming')">
              <div class="recommend-icon" style="background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)">💻</div>
              <div class="recommend-info">
                <div class="recommend-title">编程学习</div>
                <div class="recommend-desc">学习编程技能</div>
              </div>
              <el-icon class="recommend-arrow"><ArrowRight /></el-icon>
            </div>
            
            <div class="recommend-item" @click="router.push('/games')">
              <div class="recommend-icon" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)">🎮</div>
              <div class="recommend-info">
                <div class="recommend-title">学习游戏</div>
                <div class="recommend-desc">边玩边学，轻松记忆</div>
              </div>
              <el-icon class="recommend-arrow"><ArrowRight /></el-icon>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>
    
    <el-row :gutter="20" style="margin-top: 20px;">
      <!-- 学习趋势图 -->
      <el-col :span="24">
        <div class="card highlight-card">
          <h3>📈 本周学习趋势</h3>
          <div ref="chartRef" style="height: 300px;"></div>
        </div>
      </el-col>
    </el-row>
    
    <!-- 快速入口 -->
    <div class="quick-access" style="margin-top: 20px;">
      <h3>🚀 快速入口</h3>
      <el-row :gutter="15">
        <el-col :span="4">
          <div class="access-card" @click="router.push('/words/learn')">
            <div class="access-icon">📚</div>
            <div class="access-name">单词学习</div>
          </div>
        </el-col>
        <el-col :span="4">
          <div class="access-card" @click="router.push('/listening')">
            <div class="access-icon">🎧</div>
            <div class="access-name">听力练习</div>
          </div>
        </el-col>
        <el-col :span="4">
          <div class="access-card" @click="router.push('/reading')">
            <div class="access-icon">📰</div>
            <div class="access-name">阅读训练</div>
          </div>
        </el-col>
        <el-col :span="4">
          <div class="access-card" @click="router.push('/speaking')">
            <div class="access-icon">🗣️</div>
            <div class="access-name">口语跟读</div>
          </div>
        </el-col>
        <el-col :span="4">
          <div class="access-card" @click="router.push('/programming')">
            <div class="access-icon">💻</div>
            <div class="access-name">编程学习</div>
          </div>
        </el-col>
        <el-col :span="4">
          <div class="access-card" @click="router.push('/games')">
            <div class="access-icon">🎮</div>
            <div class="access-name">学习游戏</div>
          </div>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { useLearningStore } from '@/store/learning'
import { statsApi } from '@/api/stats'
import * as echarts from 'echarts'

const router = useRouter()
const learningStore = useLearningStore()

const chartRef = ref(null)
const newTodo = ref('')

const stats = reactive({
  total_words_learned: 0,
  streak_days: 0,
  total_study_duration: 0,
  programming_progress: 0
})

const dailyTask = computed(() => learningStore.dailyTask)
const todos = computed(() => learningStore.todos)

const taskProgress = computed(() => ({
  words: dailyTask.value 
    ? Math.round((dailyTask.value.completed_words / dailyTask.value.planned_words) * 100)
    : 0,
  review: dailyTask.value
    ? Math.round((dailyTask.value.completed_review / dailyTask.value.planned_review) * 100)
    : 0,
  duration: dailyTask.value
    ? Math.round((dailyTask.value.study_duration / 60) * 100)
    : 0
}))

const handleCheckIn = async () => {
  const result = await learningStore.checkIn()
  if (result.success) {
    ElMessage.success(`打卡成功！已连续打卡 ${result.streakDays} 天`)
    learningStore.fetchDailyTask()
  }
}

const addTodo = async () => {
  if (!newTodo.value.trim()) return
  await learningStore.addTodo(newTodo.value)
  newTodo.value = ''
}

const toggleTodo = async (id, completed) => {
  await learningStore.toggleTodo(id, completed)
}

const initChart = async () => {
  try {
    const weeklyData = await statsApi.getWeeklyStats()
    
    const chart = echarts.init(chartRef.value)
    chart.setOption({
      tooltip: { trigger: 'axis' },
      legend: { data: ['学习单词', '复习单词'] },
      xAxis: {
        type: 'category',
        data: weeklyData.map(d => d.date.slice(5))
      },
      yAxis: { type: 'value' },
      series: [
        {
          name: '学习单词',
          type: 'bar',
          data: weeklyData.map(d => d.words_learned),
          itemStyle: { color: '#667eea' }
        },
        {
          name: '复习单词',
          type: 'bar',
          data: weeklyData.map(d => d.words_reviewed),
          itemStyle: { color: '#43e97b' }
        }
      ]
    })
  } catch (error) {
    console.error('加载图表数据失败', error)
  }
}

const fetchStats = async () => {
  try {
    const data = await statsApi.getOverview()
    Object.assign(stats, data)
  } catch (error) {
    console.error('加载统计数据失败', error)
  }
}

onMounted(() => {
  learningStore.fetchDailyTask()
  learningStore.fetchTodos()
  fetchStats()
  initChart()
})
</script>

<style lang="scss" scoped>
.dashboard {
  .stats-row {
    margin-bottom: 20px;
  }
  
  .main-section {
    margin-bottom: 20px;
  }
  
  .highlight-card {
    border: 2px solid #667eea;
    box-shadow: 0 4px 12px rgba(102, 126, 234, 0.15) !important;
    transition: all 0.3s ease;
    
    &:hover {
      box-shadow: 0 6px 20px rgba(102, 126, 234, 0.25) !important;
      transform: translateY(-2px);
    }
  }
  
  .stat-card {
    padding: 20px;
    border-radius: 12px;
    color: #fff;
    display: flex;
    align-items: center;
    gap: 15px;
    
    .stat-icon {
      font-size: 40px;
    }
    
    .stat-info {
      .stat-value {
        font-size: 28px;
        font-weight: 700;
      }
      
      .stat-label {
        font-size: 14px;
        opacity: 0.9;
      }
    }
  }
  
  .quick-access {
    background: #fff;
    border-radius: 12px;
    padding: 20px;
    margin-bottom: 20px;
    
    h3 {
      margin: 0 0 15px 0;
      font-size: 16px;
    }
    
    .access-card {
      background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
      border-radius: 12px;
      padding: 20px 10px;
      text-align: center;
      cursor: pointer;
      transition: all 0.3s ease;
      
      &:hover {
        transform: translateY(-5px);
        box-shadow: 0 5px 15px rgba(0, 0, 0, 0.1);
      }
      
      .access-icon {
        font-size: 32px;
        margin-bottom: 8px;
      }
      
      .access-name {
        font-size: 14px;
        font-weight: 500;
        color: #333;
      }
    }
  }
  
  .card {
    background: #fff;
    border-radius: 12px;
    padding: 20px;
    height: 100%;
    display: flex;
    flex-direction: column;
    
    .card-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;
      flex-shrink: 0;
      
      h3 {
        margin: 0;
        font-size: 16px;
      }
    }
  }
  
  .main-section {
    .card {
      height: 420px;
    }
  }
  
  .task-progress {
    margin-bottom: 20px;
    flex-shrink: 0;
    
    .progress-item {
      margin-bottom: 15px;
      
      .progress-label {
        display: block;
        margin-bottom: 8px;
        font-size: 14px;
        color: #666;
      }
    }
  }
  
  .action-buttons {
    display: flex;
    gap: 15px;
    margin-top: auto;
    flex-shrink: 0;
    
    .el-button {
      flex: 1;
    }
  }
  
  .recommend-list {
    flex: 1;
    overflow-y: auto;
    
    .recommend-item {
      display: flex;
      align-items: center;
      padding: 12px;
      margin-bottom: 10px;
      border-radius: 8px;
      cursor: pointer;
      transition: all 0.3s ease;
      
      &:hover {
        background: #f5f7fa;
        transform: translateX(5px);
      }
      
      .recommend-icon {
        width: 48px;
        height: 48px;
        border-radius: 10px;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 24px;
        margin-right: 15px;
      }
      
      .recommend-info {
        flex: 1;
        
        .recommend-title {
          font-size: 15px;
          font-weight: 600;
          color: #333;
          margin-bottom: 4px;
        }
        
        .recommend-desc {
          font-size: 13px;
          color: #999;
        }
      }
      
      .recommend-arrow {
        font-size: 18px;
        color: #ccc;
      }
    }
  }
  
  .todo-input {
    margin-bottom: 15px;
    flex-shrink: 0;
  }
  
  .todo-list {
    flex: 1;
    overflow-y: auto;
    
    .todo-item {
      display: flex;
      align-items: center;
      padding: 10px 0;
      border-bottom: 1px solid #f0f0f0;
      
      &.completed .todo-content {
        text-decoration: line-through;
        color: #999;
      }
      
      .todo-content {
        margin-left: 10px;
        flex: 1;
      }
    }
  }
}
</style>
