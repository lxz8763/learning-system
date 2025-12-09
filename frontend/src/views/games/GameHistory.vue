<template>
  <div class="game-history-page">
    <div class="page-header">
      <el-button @click="goBack" text><el-icon><ArrowLeft /></el-icon> 返回</el-button>
      <h1>📊 游戏历史</h1>
    </div>

    <div class="history-container">
      <!-- 筛选器 -->
      <div class="filters">
        <el-select v-model="selectedGameId" @change="loadHistory" placeholder="全部游戏" clearable>
          <el-option label="全部游戏" :value="null" />
          <el-option
            v-for="game in games"
            :key="game.id"
            :label="game.name"
            :value="game.id"
          >
            <span>{{ game.icon }} {{ game.name }}</span>
          </el-option>
        </el-select>

        <el-date-picker
          v-model="dateRange"
          type="daterange"
          range-separator="-"
          start-placeholder="开始日期"
          end-placeholder="结束日期"
          @change="loadHistory"
        />
      </div>

      <!-- 统计卡片 -->
      <div class="stats-cards">
        <div class="stat-card">
          <div class="stat-icon">🎮</div>
          <div class="stat-info">
            <div class="stat-value">{{ totalGames }}</div>
            <div class="stat-label">总游戏次数</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon">⏱️</div>
          <div class="stat-info">
            <div class="stat-value">{{ formatTotalTime(totalTime) }}</div>
            <div class="stat-label">总游戏时长</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon">🏆</div>
          <div class="stat-info">
            <div class="stat-value">{{ highestScore }}</div>
            <div class="stat-label">最高分数</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon">💰</div>
          <div class="stat-info">
            <div class="stat-value">{{ avgScore }}</div>
            <div class="stat-label">平均分数</div>
          </div>
        </div>
      </div>

      <!-- 历史记录列表 -->
      <div class="history-list" v-loading="loading">
        <div class="history-card" v-for="record in records" :key="record.id">
          <div class="game-badge">
            <span class="game-icon">{{ getGameIcon(record.game_id) }}</span>
            <span class="game-name">{{ getGameName(record.game_id) }}</span>
          </div>

          <div class="record-stats">
            <div class="stat-item">
              <span class="label">得分</span>
              <span class="value highlight">{{ record.score }}</span>
            </div>
            <div class="stat-item">
              <span class="label">关卡</span>
              <span class="value">{{ record.level_reached }}</span>
            </div>
            <div class="stat-item">
              <span class="label">用时</span>
              <span class="value">{{ formatTime(record.time_spent) }}</span>
            </div>
          </div>

          <div class="record-details" v-if="record.game_data">
            <el-tag
              v-for="(value, key) in parseGameData(record.game_data)"
              :key="key"
              size="small"
              type="info"
            >
              {{ key }}: {{ value }}
            </el-tag>
          </div>

          <div class="record-time">
            {{ formatDateTime(record.created_at) }}
          </div>
        </div>

        <el-empty v-if="!loading && records.length === 0" description="暂无游戏记录" />

        <!-- 加载更多 -->
        <div class="load-more" v-if="hasMore && !loading">
          <el-button @click="loadMore">加载更多</el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowLeft } from '@element-plus/icons-vue'
import { getGames, getMyRecords } from '@/api/games'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'

const router = useRouter()
const loading = ref(false)
const games = ref([])
const selectedGameId = ref(null)
const dateRange = ref(null)
const records = ref([])
const currentPage = ref(1)
const pageSize = ref(20)
const hasMore = ref(true)

const totalGames = computed(() => records.value.length)
const totalTime = computed(() => records.value.reduce((sum, r) => sum + (r.time_spent || 0), 0))
const highestScore = computed(() => Math.max(...records.value.map(r => r.score), 0))
const avgScore = computed(() => {
  if (records.value.length === 0) return 0
  return Math.floor(records.value.reduce((sum, r) => sum + r.score, 0) / records.value.length)
})

const loadGames = async () => {
  try {
    const res = await getGames()
    games.value = res.games
  } catch (error) {
    ElMessage.error('获取游戏列表失败')
  }
}

const loadHistory = async (reset = true) => {
  if (reset) {
    currentPage.value = 1
    records.value = []
  }

  loading.value = true
  try {
    const params = {
      limit: pageSize.value,
      offset: (currentPage.value - 1) * pageSize.value
    }

    if (selectedGameId.value) {
      params.game_id = selectedGameId.value
    }

    const res = await getMyRecords(params)
    
    if (reset) {
      records.value = res
    } else {
      records.value = [...records.value, ...res]
    }
    
    hasMore.value = res.length === pageSize.value
  } catch (error) {
    ElMessage.error('获取历史记录失败')
  } finally {
    loading.value = false
  }
}

const loadMore = () => {
  currentPage.value++
  loadHistory(false)
}

const getGameIcon = (gameId) => {
  const game = games.value.find(g => g.id === gameId)
  return game ? game.icon : '🎮'
}

const getGameName = (gameId) => {
  const game = games.value.find(g => g.id === gameId)
  return game ? game.name : '未知游戏'
}

const parseGameData = (gameDataStr) => {
  try {
    const data = JSON.parse(gameDataStr)
    const result = {}
    
    // 格式化常见字段
    if (data.coins !== undefined) result['金币'] = data.coins
    if (data.distance !== undefined) result['距离'] = `${data.distance}m`
    if (data.max_combo !== undefined) result['最高连击'] = `x${data.max_combo}`
    if (data.difficulty !== undefined) {
      const diffMap = { easy: '简单', medium: '中等', hard: '困难' }
      result['难度'] = diffMap[data.difficulty] || data.difficulty
    }
    if (data.moves_used !== undefined) result['步数'] = data.moves_used
    if (data.completion !== undefined) result['完成度'] = `${data.completion}%`
    
    return result
  } catch {
    return {}
  }
}

const formatTime = (seconds) => {
  if (!seconds) return '-'
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  if (mins === 0) return `${secs}秒`
  return `${mins}分${secs}秒`
}

const formatTotalTime = (seconds) => {
  if (!seconds) return '0分钟'
  const hours = Math.floor(seconds / 3600)
  const mins = Math.floor((seconds % 3600) / 60)
  if (hours === 0) return `${mins}分钟`
  return `${hours}小时${mins}分钟`
}

const formatDateTime = (date) => {
  return dayjs(date).format('YYYY-MM-DD HH:mm:ss')
}

const goBack = () => {
  router.push('/games')
}

onMounted(() => {
  loadGames()
  loadHistory()
})
</script>

<style lang="scss" scoped>
.game-history-page {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  padding: 20px;
}

.page-header {
  text-align: center;
  color: white;
  margin-bottom: 30px;

  h1 {
    font-size: 36px;
    margin: 10px 0;
  }
}

.history-container {
  max-width: 1200px;
  margin: 0 auto;
}

.filters {
  display: flex;
  gap: 20px;
  margin-bottom: 30px;
  justify-content: center;
  flex-wrap: wrap;
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
  gap: 20px;
  margin-bottom: 30px;
}

.stat-card {
  background: white;
  border-radius: 15px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 15px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);

  .stat-icon {
    font-size: 40px;
  }

  .stat-info {
    flex: 1;

    .stat-value {
      font-size: 28px;
      font-weight: bold;
      color: #303133;
    }

    .stat-label {
      font-size: 14px;
      color: #909399;
      margin-top: 4px;
    }
  }
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.history-card {
  background: white;
  border-radius: 15px;
  padding: 20px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  transition: all 0.3s;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
  }

  .game-badge {
    display: flex;
    align-items: center;
    gap: 10px;
    margin-bottom: 15px;

    .game-icon {
      font-size: 24px;
    }

    .game-name {
      font-size: 18px;
      font-weight: bold;
      color: #303133;
    }
  }

  .record-stats {
    display: flex;
    gap: 40px;
    margin-bottom: 15px;

    .stat-item {
      display: flex;
      flex-direction: column;
      gap: 4px;

      .label {
        font-size: 12px;
        color: #909399;
      }

      .value {
        font-size: 20px;
        font-weight: bold;
        color: #303133;

        &.highlight {
          color: #409eff;
          font-size: 24px;
        }
      }
    }
  }

  .record-details {
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    margin-bottom: 15px;
  }

  .record-time {
    font-size: 12px;
    color: #909399;
    text-align: right;
  }
}

.load-more {
  text-align: center;
  margin-top: 20px;
}
</style>
