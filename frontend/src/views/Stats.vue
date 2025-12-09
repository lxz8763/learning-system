<template>
  <div class="stats-page">
    <!-- 顶部概览卡片 -->
    <el-row :gutter="20" class="overview-cards">
      <el-col :span="6">
        <div class="stat-card words-card">
          <div class="card-icon">📚</div>
          <div class="card-content">
            <div class="card-value">{{ overview.total_words_learned }}</div>
            <div class="card-label">已学单词</div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card programming-card">
          <div class="card-icon">💻</div>
          <div class="card-content">
            <div class="card-value">{{ overview.programming_exercises }}</div>
            <div class="card-label">编程练习</div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card streak-card">
          <div class="card-icon">🔥</div>
          <div class="card-content">
            <div class="card-value">{{ overview.streak_days }}</div>
            <div class="card-label">连续打卡</div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="stat-card duration-card">
          <div class="card-icon">⏱️</div>
          <div class="card-content">
            <div class="card-value">{{ overview.total_study_duration }}</div>
            <div class="card-label">学习时长(分)</div>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 学习模块统计 -->
    <el-row :gutter="20" class="module-stats">
      <el-col :span="6">
        <div class="module-card">
          <div class="module-header">
            <span class="module-icon">📖</span>
            <span class="module-name">单词学习</span>
          </div>
          <div class="module-stats-grid">
            <div class="stat-item">
              <div class="stat-label">已学习</div>
              <div class="stat-value">{{ moduleStats.words.learned }}</div>
            </div>
            <div class="stat-item">
              <div class="stat-label">已掌握</div>
              <div class="stat-value">{{ moduleStats.words.mastered }}</div>
            </div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="module-card">
          <div class="module-header">
            <span class="module-icon">🎧</span>
            <span class="module-name">英语听力</span>
          </div>
          <div class="module-stats-grid">
            <div class="stat-item">
              <div class="stat-label">练习次数</div>
              <div class="stat-value">{{ moduleStats.listening.count }}</div>
            </div>
            <div class="stat-item">
              <div class="stat-label">累计时长</div>
              <div class="stat-value">{{ moduleStats.listening.duration }}分</div>
            </div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="module-card">
          <div class="module-header">
            <span class="module-icon">📰</span>
            <span class="module-name">阅读训练</span>
          </div>
          <div class="module-stats-grid">
            <div class="stat-item">
              <div class="stat-label">阅读文章</div>
              <div class="stat-value">{{ moduleStats.reading.count }}</div>
            </div>
            <div class="stat-item">
              <div class="stat-label">正确率</div>
              <div class="stat-value">{{ moduleStats.reading.accuracy }}%</div>
            </div>
          </div>
        </div>
      </el-col>
      <el-col :span="6">
        <div class="module-card">
          <div class="module-header">
            <span class="module-icon">💻</span>
            <span class="module-name">编程学习</span>
          </div>
          <div class="module-stats-grid">
            <div class="stat-item">
              <div class="stat-label">完成练习</div>
              <div class="stat-value">{{ moduleStats.programming.completed }}</div>
            </div>
            <div class="stat-item">
              <div class="stat-label">通过率</div>
              <div class="stat-value">{{ moduleStats.programming.passRate }}%</div>
            </div>
          </div>
        </div>
      </el-col>
    </el-row>

    <!-- 图表区域 -->
    <el-row :gutter="20" class="charts-row">
      <!-- 周学习趋势 -->
      <el-col :span="16">
        <el-card class="chart-card">
          <template #header>
            <div class="card-header">
              <span>📈 学习趋势</span>
              <el-radio-group v-model="chartType" size="small">
                <el-radio-button value="week">本周</el-radio-button>
                <el-radio-button value="month">本月</el-radio-button>
              </el-radio-group>
            </div>
          </template>
          <div ref="trendChartRef" class="chart-container"></div>
        </el-card>
      </el-col>

      <!-- 掌握度分布 -->
      <el-col :span="8">
        <el-card class="chart-card">
          <template #header>
            <span>🥧 掌握度分布</span>
          </template>
          <div ref="masteryChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 单词统计详情 -->
    <el-row :gutter="20" class="word-stats-row">
      <el-col :span="12">
        <el-card class="word-stats-card">
          <template #header>
            <span>📊 单词学习详情</span>
          </template>
          <div class="word-stats-grid">
            <div class="word-stat-item">
              <div class="stat-number">{{ wordStats.total_learned }}</div>
              <div class="stat-desc">累计学习</div>
            </div>
            <div class="word-stat-item">
              <div class="stat-number today">{{ wordStats.today_review }}</div>
              <div class="stat-desc">今日待复习</div>
            </div>
            <div class="word-stat-item">
              <div class="stat-number mastered">{{ wordStats.mastered }}</div>
              <div class="stat-desc">已掌握</div>
            </div>
            <div class="word-stat-item">
              <div class="stat-number learning">{{ wordStats.learning }}</div>
              <div class="stat-desc">学习中</div>
            </div>
          </div>
        </el-card>
      </el-col>

      <el-col :span="12">
        <el-card class="calendar-card">
          <template #header>
            <div class="card-header">
              <span>📅 学习日历</span>
              <el-date-picker
                v-model="selectedMonth"
                type="month"
                placeholder="选择月份"
                format="YYYY年MM月"
                value-format="YYYY-MM"
                size="small"
                @change="fetchMonthlyStats"
              />
            </div>
          </template>
          <div ref="calendarChartRef" class="chart-container calendar-chart"></div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 学习时长统计 -->
    <el-row :gutter="20" class="duration-row">
      <el-col :span="24">
        <el-card class="duration-card">
          <template #header>
            <span>⏱️ 学习时长统计</span>
          </template>
          <div ref="durationChartRef" class="chart-container"></div>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, watch, onUnmounted } from 'vue'
import { statsApi } from '@/api/stats'
import * as echarts from 'echarts'

// 响应式数据
const overview = reactive({
  total_words_learned: 0,
  programming_exercises: 0,
  streak_days: 0,
  total_study_duration: 0
})

const moduleStats = reactive({
  words: {
    learned: 0,
    mastered: 0
  },
  listening: {
    count: 0,
    duration: 0
  },
  reading: {
    count: 0,
    accuracy: 0
  },
  programming: {
    completed: 0,
    passRate: 0
  }
})

const wordStats = reactive({
  total_learned: 0,
  today_review: 0,
  mastered: 0,
  learning: 0
})

// 获取模块统计数据
const fetchModuleStats = async () => {
  try {
    const data = await statsApi.getModuleStats()
    Object.assign(moduleStats, data)
  } catch (error) {
    console.error('获取模块统计失败', error)
  }
}

const chartType = ref('week')
const selectedMonth = ref(new Date().toISOString().slice(0, 7))

// 图表引用
const trendChartRef = ref(null)
const masteryChartRef = ref(null)
const calendarChartRef = ref(null)
const durationChartRef = ref(null)

let trendChart = null
let masteryChart = null
let calendarChart = null
let durationChart = null

// 获取概览数据
const fetchOverview = async () => {
  try {
    const data = await statsApi.getOverview()
    Object.assign(overview, data)
    overview.programming_exercises = data.programming_exercises || 0
  } catch (error) {
    console.error('获取概览数据失败', error)
  }
}

// 获取单词统计
const fetchWordStats = async () => {
  try {
    const data = await statsApi.getWordStats()
    Object.assign(wordStats, data)
  } catch (error) {
    console.error('获取单词统计失败', error)
  }
}

// 初始化趋势图
const initTrendChart = async () => {
  try {
    const weeklyData = await statsApi.getWeeklyStats()
    
    trendChart = echarts.init(trendChartRef.value)
    trendChart.setOption({
      tooltip: {
        trigger: 'axis',
        axisPointer: { type: 'shadow' }
      },
      legend: {
        data: ['学习单词', '复习单词', '学习时长(分钟)'],
        bottom: 0
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '15%',
        containLabel: true
      },
      xAxis: {
        type: 'category',
        data: weeklyData.map(d => {
          const date = new Date(d.date)
          return `${date.getMonth() + 1}/${date.getDate()}`
        }),
        axisLabel: { color: '#666' }
      },
      yAxis: [
        {
          type: 'value',
          name: '单词数',
          axisLabel: { color: '#666' }
        },
        {
          type: 'value',
          name: '时长(分)',
          axisLabel: { color: '#666' }
        }
      ],
      series: [
        {
          name: '学习单词',
          type: 'bar',
          data: weeklyData.map(d => d.words_learned),
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#667eea' },
              { offset: 1, color: '#764ba2' }
            ])
          },
          barMaxWidth: 30
        },
        {
          name: '复习单词',
          type: 'bar',
          data: weeklyData.map(d => d.words_reviewed),
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#43e97b' },
              { offset: 1, color: '#38f9d7' }
            ])
          },
          barMaxWidth: 30
        },
        {
          name: '学习时长(分钟)',
          type: 'line',
          yAxisIndex: 1,
          data: weeklyData.map(d => d.study_duration),
          smooth: true,
          itemStyle: { color: '#f5576c' },
          lineStyle: { width: 3 },
          areaStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: 'rgba(245, 87, 108, 0.3)' },
              { offset: 1, color: 'rgba(245, 87, 108, 0.05)' }
            ])
          }
        }
      ]
    })
  } catch (error) {
    console.error('初始化趋势图失败', error)
  }
}

// 初始化掌握度饼图
const initMasteryChart = async () => {
  try {
    const masteryData = await statsApi.getWordMastery()
    
    masteryChart = echarts.init(masteryChartRef.value)
    masteryChart.setOption({
      tooltip: {
        trigger: 'item',
        formatter: '{b}: {c} ({d}%)'
      },
      legend: {
        orient: 'horizontal',
        bottom: 0,
        data: masteryData.map(d => d.name)
      },
      color: ['#43e97b', '#667eea', '#ffc107', '#f5576c'],
      series: [
        {
          type: 'pie',
          radius: ['40%', '70%'],
          center: ['50%', '45%'],
          avoidLabelOverlap: true,
          itemStyle: {
            borderRadius: 8,
            borderColor: '#fff',
            borderWidth: 2
          },
          label: {
            show: true,
            formatter: '{b}\n{c}个',
            fontSize: 12
          },
          emphasis: {
            label: {
              show: true,
              fontSize: 14,
              fontWeight: 'bold'
            }
          },
          data: masteryData
        }
      ]
    })
  } catch (error) {
    console.error('初始化掌握度图失败', error)
  }
}

// 获取月度统计并渲染日历
const fetchMonthlyStats = async () => {
  try {
    const [year, month] = selectedMonth.value.split('-').map(Number)
    const monthlyData = await statsApi.getMonthlyStats(year, month)
    
    initCalendarChart(monthlyData, year, month)
  } catch (error) {
    console.error('获取月度统计失败', error)
  }
}

// 初始化日历热力图
const initCalendarChart = (monthlyData, year, month) => {
  if (!calendarChart) {
    calendarChart = echarts.init(calendarChartRef.value)
  }
  
  // 计算该月的范围
  const startDate = `${year}-${String(month).padStart(2, '0')}-01`
  const lastDay = new Date(year, month, 0).getDate()
  const endDate = `${year}-${String(month).padStart(2, '0')}-${lastDay}`
  
  // 转换数据格式
  const heatmapData = monthlyData.map(d => [d.date, d.words_learned])
  
  calendarChart.setOption({
    tooltip: {
      formatter: function(params) {
        const date = params.data[0]
        const count = params.data[1]
        return `${date}<br/>学习单词: ${count}个`
      }
    },
    visualMap: {
      min: 0,
      max: 50,
      calculable: true,
      orient: 'horizontal',
      left: 'center',
      bottom: 0,
      inRange: {
        color: ['#ebedf0', '#c6e48b', '#7bc96f', '#239a3b', '#196127']
      }
    },
    calendar: {
      top: 30,
      left: 30,
      right: 30,
      cellSize: ['auto', 20],
      range: [startDate, endDate],
      itemStyle: {
        borderWidth: 3,
        borderColor: '#fff'
      },
      splitLine: {
        show: false
      },
      dayLabel: {
        firstDay: 1,
        nameMap: ['日', '一', '二', '三', '四', '五', '六']
      },
      monthLabel: {
        show: false
      },
      yearLabel: {
        show: false
      }
    },
    series: [{
      type: 'heatmap',
      coordinateSystem: 'calendar',
      data: heatmapData
    }]
  })
}

// 初始化学习时长条形图
const initDurationChart = async () => {
  try {
    const weeklyData = await statsApi.getWeeklyStats()
    
    durationChart = echarts.init(durationChartRef.value)
    durationChart.setOption({
      tooltip: {
        trigger: 'axis',
        formatter: '{b}<br/>学习时长: {c} 分钟'
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        containLabel: true
      },
      xAxis: {
        type: 'category',
        data: weeklyData.map(d => {
          const date = new Date(d.date)
          const weekday = ['周日', '周一', '周二', '周三', '周四', '周五', '周六']
          return weekday[date.getDay()]
        }),
        axisLabel: { color: '#666' }
      },
      yAxis: {
        type: 'value',
        name: '分钟',
        axisLabel: { color: '#666' }
      },
      series: [{
        type: 'bar',
        data: weeklyData.map((d, i) => ({
          value: d.study_duration,
          itemStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              { offset: 0, color: '#4facfe' },
              { offset: 1, color: '#00f2fe' }
            ]),
            borderRadius: [8, 8, 0, 0]
          }
        })),
        barMaxWidth: 50,
        label: {
          show: true,
          position: 'top',
          color: '#666',
          formatter: '{c}'
        }
      }]
    })
  } catch (error) {
    console.error('初始化时长图失败', error)
  }
}

// 窗口大小变化时重置图表
const handleResize = () => {
  trendChart?.resize()
  masteryChart?.resize()
  calendarChart?.resize()
  durationChart?.resize()
}

// 监听图表类型变化
watch(chartType, () => {
  // 可以添加周/月切换逻辑
  initTrendChart()
})

onMounted(async () => {
  await fetchOverview()
  await fetchWordStats()
  await fetchModuleStats()
  await initTrendChart()
  await initMasteryChart()
  await fetchMonthlyStats()
  await initDurationChart()
  
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  trendChart?.dispose()
  masteryChart?.dispose()
  calendarChart?.dispose()
  durationChart?.dispose()
})
</script>

<style lang="scss" scoped>
.stats-page {
  padding: 20px;
  background: #f5f7fa;
  min-height: calc(100vh - 60px);
}

.overview-cards {
  margin-bottom: 20px;
}

.module-stats {
  margin-bottom: 20px;
}

.module-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  transition: all 0.3s ease;
  
  &:hover {
    transform: translateY(-3px);
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  }
  
  .module-header {
    display: flex;
    align-items: center;
    margin-bottom: 15px;
    padding-bottom: 12px;
    border-bottom: 2px solid #f0f0f0;
    
    .module-icon {
      font-size: 24px;
      margin-right: 10px;
    }
    
    .module-name {
      font-size: 16px;
      font-weight: 600;
      color: #333;
    }
  }
  
  .module-stats-grid {
    display: flex;
    justify-content: space-between;
    gap: 10px;
    
    .stat-item {
      flex: 1;
      text-align: center;
      padding: 12px;
      background: #f8f9fa;
      border-radius: 8px;
      
      .stat-label {
        font-size: 12px;
        color: #999;
        margin-bottom: 4px;
      }
      
      .stat-value {
        font-size: 20px;
        font-weight: 700;
        color: #333;
      }
    }
  }
}

.stat-card {
  padding: 24px;
  border-radius: 16px;
  display: flex;
  align-items: center;
  gap: 16px;
  color: #fff;
  box-shadow: 0 4px 15px rgba(0, 0, 0, 0.1);
  transition: transform 0.3s, box-shadow 0.3s;
  
  &:hover {
    transform: translateY(-5px);
    box-shadow: 0 8px 25px rgba(0, 0, 0, 0.15);
  }
  
  .card-icon {
    font-size: 48px;
  }
  
  .card-content {
    .card-value {
      font-size: 32px;
      font-weight: 700;
      line-height: 1.2;
    }
    
    .card-label {
      font-size: 14px;
      opacity: 0.9;
      margin-top: 4px;
    }
  }
  
  &.words-card {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  }
  
  &.programming-card {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  }
  
  &.streak-card {
    background: linear-gradient(135deg, #fa709a 0%, #fee140 100%);
  }
  
  &.duration-card {
    background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
  }
}

.charts-row, .word-stats-row, .duration-row {
  margin-bottom: 20px;
}

.chart-card, .word-stats-card, .calendar-card, .duration-card {
  border-radius: 16px;
  
  :deep(.el-card__header) {
    padding: 16px 20px;
    border-bottom: 1px solid #f0f0f0;
    
    span {
      font-size: 16px;
      font-weight: 600;
    }
  }
  
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
}

.chart-container {
  height: 300px;
}

.calendar-chart {
  height: 200px;
}

.word-stats-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  padding: 10px;
  
  .word-stat-item {
    text-align: center;
    padding: 20px;
    background: #f8f9fa;
    border-radius: 12px;
    transition: all 0.3s;
    
    &:hover {
      background: #e8f4ff;
      transform: scale(1.02);
    }
    
    .stat-number {
      font-size: 36px;
      font-weight: 700;
      color: #333;
      
      &.today {
        color: #f5576c;
      }
      
      &.mastered {
        color: #43e97b;
      }
      
      &.learning {
        color: #667eea;
      }
    }
    
    .stat-desc {
      font-size: 14px;
      color: #666;
      margin-top: 8px;
    }
  }
}

:deep(.el-radio-button__inner) {
  border-radius: 8px !important;
}

:deep(.el-card) {
  border: none;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
}
</style>
