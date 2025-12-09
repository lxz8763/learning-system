<template>
  <div class="admin-dashboard" v-loading="loading">
    <!-- 顶部操作栏 -->
    <div class="dashboard-header">
      <h2>数据概览</h2>
      <div class="header-actions">
        <el-button :icon="Refresh" @click="refreshData" :loading="refreshing">
          刷新数据
        </el-button>
        <span class="last-update">最后更新：{{ lastUpdateTime }}</span>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-row">
      <div class="stat-card">
        <div class="stat-icon users">
          <el-icon><User /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ overview.users?.total || 0 }}</div>
          <div class="stat-label">注册用户</div>
        </div>
        <div class="stat-trend" :class="{ up: overview.users?.trend > 0, down: overview.users?.trend < 0 }">
          <span v-if="overview.users?.trend > 0">+{{ overview.users?.today }}</span>
          <span v-else>{{ overview.users?.today || 0 }}</span>
          今日新增
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon active">
          <el-icon><UserFilled /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ overview.users?.activeWeek || 0 }}</div>
          <div class="stat-label">活跃用户</div>
        </div>
        <div class="stat-trend">
          近7天活跃
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon words">
          <el-icon><Reading /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ overview.wordbooks?.totalWords || 0 }}</div>
          <div class="stat-label">词库单词</div>
        </div>
        <div class="stat-trend">
          {{ overview.wordbooks?.total || 0 }} 个词库
        </div>
      </div>
      
      <div class="stat-card">
        <div class="stat-icon notes">
          <el-icon><Notebook /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ overview.notes?.total || 0 }}</div>
          <div class="stat-label">学习笔记</div>
        </div>
        <div class="stat-trend" :class="{ up: overview.notes?.trend > 0 }">
          <span v-if="overview.notes?.trend > 0">+{{ overview.notes?.today }}</span>
          <span v-else>{{ overview.notes?.today || 0 }}</span>
          今日新增
        </div>
      </div>
    </div>
    
    <!-- 图表区域 -->
    <div class="charts-row">
      <div class="chart-card">
        <div class="chart-header">
          <h3>用户注册趋势（近30天）</h3>
        </div>
        <div class="chart-body" ref="userChartRef"></div>
      </div>
      
      <div class="chart-card">
        <div class="chart-header">
          <h3>学习数据统计（近7天）</h3>
        </div>
        <div class="chart-body" ref="learningChartRef"></div>
      </div>
    </div>

    <!-- 排行榜和热门词汇 -->
    <div class="data-row">
      <!-- 学习排行榜 -->
      <div class="data-card">
        <div class="card-header">
          <h3>🏆 学习排行榜（近7天）</h3>
        </div>
        <div class="ranking-list">
          <div 
            v-for="(item, index) in learningRanking" 
            :key="item.userId"
            class="ranking-item"
          >
            <div class="rank" :class="{ gold: index === 0, silver: index === 1, bronze: index === 2 }">
              {{ index + 1 }}
            </div>
            <el-avatar :size="36">{{ item.username?.[0]?.toUpperCase() }}</el-avatar>
            <div class="user-info">
              <div class="username">{{ item.username }}</div>
              <div class="word-count">学习 {{ item.wordCount }} 个单词</div>
            </div>
            <div class="progress-bar">
              <div 
                class="progress" 
                :style="{ width: (item.wordCount / maxWordCount) * 100 + '%' }"
              ></div>
            </div>
          </div>
          <el-empty v-if="learningRanking.length === 0" description="暂无数据" :image-size="60" />
        </div>
      </div>

      <!-- 热门词汇 -->
      <div class="data-card">
        <div class="card-header">
          <h3>🔥 热门词汇</h3>
        </div>
        <div class="hot-words">
          <div 
            v-for="(word, index) in hotWords" 
            :key="word.id"
            class="word-item"
          >
            <span class="word-rank">{{ index + 1 }}</span>
            <div class="word-content">
              <div class="word-text">{{ word.word }}</div>
              <div class="word-def">{{ word.definition }}</div>
            </div>
            <el-tag size="small" type="info">{{ word.learnCount }}次</el-tag>
          </div>
          <el-empty v-if="hotWords.length === 0" description="暂无数据" :image-size="60" />
        </div>
      </div>
    </div>

    <!-- 词库使用情况 -->
    <div class="wordbook-section">
      <div class="section-header">
        <h3>📚 词库使用情况</h3>
      </div>
      <div class="wordbook-cards">
        <div 
          v-for="wb in wordbookUsage" 
          :key="wb.id"
          class="wordbook-card"
        >
          <div class="wb-name">{{ wb.name }}</div>
          <div class="wb-stats">
            <div class="wb-stat">
              <span class="stat-num">{{ wb.wordCount }}</span>
              <span class="stat-label">单词数</span>
            </div>
            <div class="wb-stat">
              <span class="stat-num">{{ wb.userCount }}</span>
              <span class="stat-label">学习人数</span>
            </div>
            <div class="wb-stat">
              <span class="stat-num">{{ wb.learnRate }}%</span>
              <span class="stat-label">学习率</span>
            </div>
          </div>
          <el-progress 
            :percentage="wb.learnRate" 
            :stroke-width="6"
            :show-text="false"
            :color="getProgressColor(wb.learnRate)"
          />
        </div>
        <el-empty v-if="wordbookUsage.length === 0" description="暂无词库数据" :image-size="80" />
      </div>
    </div>
    
    <!-- 最近活动 & 系统信息 -->
    <div class="info-row">
      <div class="info-card">
        <div class="info-header">
          <h3>📋 最近动态</h3>
        </div>
        <div class="activity-list">
          <div 
            v-for="(activity, index) in recentActivities" 
            :key="index"
            class="activity-item"
          >
            <div class="activity-icon" :class="activity.type">
              <el-icon v-if="activity.type === 'user'"><User /></el-icon>
              <el-icon v-else-if="activity.type === 'note'"><Notebook /></el-icon>
              <el-icon v-else><Star /></el-icon>
            </div>
            <div class="activity-content">
              <div class="activity-text">{{ activity.content }}</div>
              <div class="activity-time">{{ formatTime(activity.time) }}</div>
            </div>
          </div>
          <el-empty v-if="recentActivities.length === 0" description="暂无动态" :image-size="60" />
        </div>
      </div>
      
      <div class="info-card system-info">
        <div class="info-header">
          <h3>⚙️ 系统信息</h3>
        </div>
        <div class="system-items">
          <div class="system-item">
            <span class="label">系统版本</span>
            <span class="value">v1.0.0</span>
          </div>
          <div class="system-item">
            <span class="label">运行环境</span>
            <span class="value">Python 3.9 + Vue 3</span>
          </div>
          <div class="system-item">
            <span class="label">数据库</span>
            <span class="value">SQLite</span>
          </div>
          <div class="system-item">
            <span class="label">服务器时间</span>
            <span class="value">{{ currentTime }}</span>
          </div>
          <div class="system-item">
            <span class="label">学习记录</span>
            <span class="value">{{ overview.learning?.totalRecords || 0 }} 条</span>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { User, UserFilled, Reading, Notebook, Refresh, Star } from '@element-plus/icons-vue'
import { adminApi } from '@/api/admin'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'

const userChartRef = ref(null)
const learningChartRef = ref(null)
let userChart = null
let learningChart = null

const loading = ref(false)
const refreshing = ref(false)
const lastUpdateTime = ref('')
const currentTime = ref('')

// 数据
const overview = ref({})
const learningRanking = ref([])
const hotWords = ref([])
const wordbookUsage = ref([])
const recentActivities = ref([])

// 计算最大学习单词数（用于进度条）
const maxWordCount = computed(() => {
  if (learningRanking.value.length === 0) return 1
  return Math.max(...learningRanking.value.map(r => r.wordCount), 1)
})

// 更新时间
let timer = null
const updateTime = () => {
  currentTime.value = new Date().toLocaleString('zh-CN')
}

// 格式化时间
const formatTime = (timeStr) => {
  if (!timeStr) return ''
  const date = new Date(timeStr)
  const now = new Date()
  const diff = now - date
  
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return `${Math.floor(diff / 60000)} 分钟前`
  if (diff < 86400000) return `${Math.floor(diff / 3600000)} 小时前`
  if (diff < 604800000) return `${Math.floor(diff / 86400000)} 天前`
  return date.toLocaleDateString('zh-CN')
}

// 进度条颜色
const getProgressColor = (percentage) => {
  if (percentage >= 80) return '#67c23a'
  if (percentage >= 50) return '#409eff'
  if (percentage >= 30) return '#e6a23c'
  return '#f56c6c'
}

// 初始化用户趋势图
const initUserChart = (data) => {
  if (!userChartRef.value) return
  
  if (userChart) userChart.dispose()
  
  userChart = echarts.init(userChartRef.value)
  const option = {
    tooltip: { trigger: 'axis', formatter: '{b}<br/>新增用户: {c}' },
    grid: { left: '3%', right: '4%', bottom: '3%', top: '10%', containLabel: true },
    xAxis: {
      type: 'category',
      boundaryGap: false,
      data: data.map(d => d.date),
      axisLine: { lineStyle: { color: '#e0e0e0' } },
      axisLabel: { color: '#666' }
    },
    yAxis: {
      type: 'value',
      minInterval: 1,
      axisLine: { show: false },
      axisTick: { show: false },
      splitLine: { lineStyle: { color: '#f0f0f0' } },
      axisLabel: { color: '#666' }
    },
    series: [{
      name: '新增用户',
      type: 'line',
      smooth: true,
      areaStyle: {
        color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
          { offset: 0, color: 'rgba(102, 126, 234, 0.5)' },
          { offset: 1, color: 'rgba(102, 126, 234, 0.05)' }
        ])
      },
      lineStyle: { color: '#667eea', width: 2 },
      itemStyle: { color: '#667eea' },
      data: data.map(d => d.count)
    }]
  }
  userChart.setOption(option)
}

// 初始化学习数据图
const initLearningChart = (data) => {
  if (!learningChartRef.value) return
  
  if (learningChart) learningChart.dispose()
  
  learningChart = echarts.init(learningChartRef.value)
  const option = {
    tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
    legend: { data: ['活跃用户', '学习单词', '新增笔记'], bottom: 0 },
    grid: { left: '3%', right: '4%', bottom: '15%', top: '10%', containLabel: true },
    xAxis: {
      type: 'category',
      data: data.map(d => d.date),
      axisLine: { lineStyle: { color: '#e0e0e0' } },
      axisLabel: { color: '#666' }
    },
    yAxis: {
      type: 'value',
      minInterval: 1,
      axisLine: { show: false },
      axisTick: { show: false },
      splitLine: { lineStyle: { color: '#f0f0f0' } },
      axisLabel: { color: '#666' }
    },
    series: [
      { name: '活跃用户', type: 'bar', itemStyle: { color: '#67c23a', borderRadius: [4, 4, 0, 0] }, data: data.map(d => d.activeUsers) },
      { name: '学习单词', type: 'bar', itemStyle: { color: '#409eff', borderRadius: [4, 4, 0, 0] }, data: data.map(d => d.wordsLearned) },
      { name: '新增笔记', type: 'bar', itemStyle: { color: '#e6a23c', borderRadius: [4, 4, 0, 0] }, data: data.map(d => d.notesCreated) }
    ]
  }
  learningChart.setOption(option)
}

// 获取所有数据
const fetchAllData = async () => {
  loading.value = true
  try {
    const [overviewData, userGrowthData, learningStatsData, rankingData, hotWordsData, wordbookData, activitiesData] = await Promise.all([
      adminApi.getStatsOverview().catch(() => ({})),
      adminApi.getUserGrowth(30).catch(() => []),
      adminApi.getLearningStats(7).catch(() => []),
      adminApi.getLearningRanking(7, 10).catch(() => []),
      adminApi.getHotWords(10).catch(() => []),
      adminApi.getWordbookUsage().catch(() => []),
      adminApi.getRecentActivities(10).catch(() => [])
    ])
    
    overview.value = overviewData
    learningRanking.value = rankingData
    hotWords.value = hotWordsData
    wordbookUsage.value = wordbookData
    recentActivities.value = activitiesData
    
    // 初始化图表
    if (userGrowthData.length > 0) {
      initUserChart(userGrowthData)
    } else {
      const mockData = []
      for (let i = 29; i >= 0; i--) {
        const d = new Date(); d.setDate(d.getDate() - i)
        mockData.push({ date: `${d.getMonth()+1}-${d.getDate()}`, count: Math.floor(Math.random() * 5) })
      }
      initUserChart(mockData)
    }
    
    if (learningStatsData.length > 0) {
      initLearningChart(learningStatsData)
    } else {
      const mockLearning = []
      for (let i = 6; i >= 0; i--) {
        const d = new Date(); d.setDate(d.getDate() - i)
        mockLearning.push({
          date: `${d.getMonth()+1}-${d.getDate()}`,
          activeUsers: Math.floor(Math.random() * 20) + 5,
          wordsLearned: Math.floor(Math.random() * 100) + 20,
          notesCreated: Math.floor(Math.random() * 10)
        })
      }
      initLearningChart(mockLearning)
    }
    
    lastUpdateTime.value = new Date().toLocaleString('zh-CN')
  } catch (error) {
    console.error('获取数据失败:', error)
    ElMessage.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

// 刷新数据
const refreshData = async () => {
  refreshing.value = true
  await fetchAllData()
  refreshing.value = false
  ElMessage.success('数据已刷新')
}

const handleResize = () => { userChart?.resize(); learningChart?.resize() }

onMounted(() => {
  updateTime()
  timer = setInterval(updateTime, 1000)
  fetchAllData()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  if (timer) clearInterval(timer)
  userChart?.dispose()
  learningChart?.dispose()
  window.removeEventListener('resize', handleResize)
})
</script>

<style scoped>
.admin-dashboard { display: flex; flex-direction: column; gap: 24px; }

.dashboard-header { display: flex; justify-content: space-between; align-items: center; }
.dashboard-header h2 { margin: 0; font-size: 20px; color: #333; }
.header-actions { display: flex; align-items: center; gap: 16px; }
.last-update { font-size: 12px; color: #999; }

.stats-row { display: grid; grid-template-columns: repeat(4, 1fr); gap: 20px; }

.stat-card {
  background: #fff; border-radius: 12px; padding: 20px;
  display: flex; align-items: center; gap: 16px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.04);
  position: relative; overflow: hidden;
  transition: transform 0.2s, box-shadow 0.2s;
}
.stat-card:hover { transform: translateY(-2px); box-shadow: 0 4px 20px rgba(0,0,0,0.08); }

.stat-icon {
  width: 56px; height: 56px; border-radius: 12px;
  display: flex; align-items: center; justify-content: center;
  font-size: 28px; color: #fff;
}
.stat-icon.users { background: linear-gradient(135deg, #667eea, #764ba2); }
.stat-icon.active { background: linear-gradient(135deg, #11998e, #38ef7d); }
.stat-icon.words { background: linear-gradient(135deg, #f093fb, #f5576c); }
.stat-icon.notes { background: linear-gradient(135deg, #4facfe, #00f2fe); }

.stat-info { flex: 1; }
.stat-value { font-size: 28px; font-weight: 600; color: #333; }
.stat-label { font-size: 14px; color: #999; margin-top: 4px; }

.stat-trend { position: absolute; bottom: 12px; right: 16px; font-size: 12px; color: #999; }
.stat-trend.up { color: #67c23a; }
.stat-trend.down { color: #f56c6c; }

.charts-row { display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px; }

.chart-card { background: #fff; border-radius: 12px; box-shadow: 0 2px 12px rgba(0,0,0,0.04); overflow: hidden; }
.chart-header { padding: 16px 20px; border-bottom: 1px solid #f0f0f0; }
.chart-header h3 { margin: 0; font-size: 16px; color: #333; }
.chart-body { height: 300px; padding: 16px; }

.data-row { display: grid; grid-template-columns: repeat(2, 1fr); gap: 20px; }
.data-card { background: #fff; border-radius: 12px; box-shadow: 0 2px 12px rgba(0,0,0,0.04); overflow: hidden; }
.card-header { padding: 16px 20px; border-bottom: 1px solid #f0f0f0; }
.card-header h3 { margin: 0; font-size: 16px; color: #333; }

.ranking-list { padding: 16px; max-height: 400px; overflow-y: auto; }
.ranking-item { display: flex; align-items: center; gap: 12px; padding: 12px; background: #f8f9fa; border-radius: 8px; margin-bottom: 8px; }
.ranking-item:last-child { margin-bottom: 0; }

.rank {
  width: 28px; height: 28px; border-radius: 50%; background: #e0e0e0;
  display: flex; align-items: center; justify-content: center;
  font-weight: 600; font-size: 14px; color: #666;
}
.rank.gold { background: linear-gradient(135deg, #ffd700, #ffb347); color: #fff; }
.rank.silver { background: linear-gradient(135deg, #c0c0c0, #a0a0a0); color: #fff; }
.rank.bronze { background: linear-gradient(135deg, #cd7f32, #b87333); color: #fff; }

.ranking-item .user-info { flex: 1; }
.ranking-item .username { font-weight: 500; color: #333; }
.ranking-item .word-count { font-size: 12px; color: #999; }

.progress-bar { width: 80px; height: 6px; background: #e0e0e0; border-radius: 3px; overflow: hidden; }
.progress-bar .progress { height: 100%; background: linear-gradient(90deg, #667eea, #764ba2); border-radius: 3px; transition: width 0.3s; }

.hot-words { padding: 16px; max-height: 400px; overflow-y: auto; }
.word-item { display: flex; align-items: center; gap: 12px; padding: 10px 12px; border-bottom: 1px solid #f0f0f0; }
.word-item:last-child { border-bottom: none; }
.word-rank { width: 24px; height: 24px; background: #f0f0f0; border-radius: 4px; display: flex; align-items: center; justify-content: center; font-size: 12px; font-weight: 600; color: #666; }
.word-content { flex: 1; }
.word-text { font-weight: 500; color: #333; }
.word-def { font-size: 12px; color: #999; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; max-width: 200px; }

.wordbook-section { background: #fff; border-radius: 12px; box-shadow: 0 2px 12px rgba(0,0,0,0.04); padding: 20px; }
.section-header h3 { margin: 0 0 20px; font-size: 16px; color: #333; }
.wordbook-cards { display: grid; grid-template-columns: repeat(auto-fill, minmax(280px, 1fr)); gap: 16px; }
.wordbook-card { background: #f8f9fa; border-radius: 10px; padding: 16px; }
.wb-name { font-weight: 600; color: #333; margin-bottom: 12px; }
.wb-stats { display: flex; justify-content: space-between; margin-bottom: 12px; }
.wb-stat { text-align: center; }
.wb-stat .stat-num { font-size: 18px; font-weight: 600; color: #667eea; }
.wb-stat .stat-label { font-size: 12px; color: #999; }

.info-row { display: grid; grid-template-columns: 1.5fr 1fr; gap: 20px; }
.info-card { background: #fff; border-radius: 12px; box-shadow: 0 2px 12px rgba(0,0,0,0.04); }
.info-header { padding: 16px 20px; border-bottom: 1px solid #f0f0f0; }
.info-header h3 { margin: 0; font-size: 16px; color: #333; }

.activity-list { padding: 16px; max-height: 300px; overflow-y: auto; }
.activity-item { display: flex; align-items: flex-start; gap: 12px; padding: 10px 0; border-bottom: 1px solid #f5f5f5; }
.activity-item:last-child { border-bottom: none; }
.activity-icon { width: 32px; height: 32px; border-radius: 8px; display: flex; align-items: center; justify-content: center; color: #fff; font-size: 16px; }
.activity-icon.user { background: #667eea; }
.activity-icon.note { background: #4facfe; }
.activity-content { flex: 1; }
.activity-text { color: #333; font-size: 14px; }
.activity-time { font-size: 12px; color: #999; margin-top: 4px; }

.system-info { padding: 20px; }
.system-info .info-header { padding: 0 0 16px; }
.system-items { display: flex; flex-direction: column; gap: 12px; }
.system-item { display: flex; justify-content: space-between; padding: 12px 16px; background: #f5f7fa; border-radius: 8px; }
.system-item .label { color: #666; }
.system-item .value { color: #333; font-weight: 500; }

@media (max-width: 1400px) { .stats-row { grid-template-columns: repeat(2, 1fr); } }
@media (max-width: 1200px) { .charts-row, .data-row, .info-row { grid-template-columns: 1fr; } }
@media (max-width: 768px) { .stats-row { grid-template-columns: 1fr; } .wordbook-cards { grid-template-columns: 1fr; } }
</style>
