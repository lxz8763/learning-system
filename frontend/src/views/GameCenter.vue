<template>
  <div class="game-center">
    <!-- 顶部统计卡片 -->
    <div class="stats-overview">
      <el-row :gutter="20">
        <el-col :span="6">
          <div class="stat-card">
            <div class="stat-icon games"><el-icon><Trophy /></el-icon></div>
            <div class="stat-info">
              <div class="stat-value">{{ dashboard.total_games_played }}</div>
              <div class="stat-label">游戏次数</div>
            </div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card">
            <div class="stat-icon time"><el-icon><Timer /></el-icon></div>
            <div class="stat-info">
              <div class="stat-value">{{ formatTime(dashboard.total_play_time) }}</div>
              <div class="stat-label">游戏时长</div>
            </div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card">
            <div class="stat-icon achievements"><el-icon><Medal /></el-icon></div>
            <div class="stat-info">
              <div class="stat-value">{{ dashboard.unlocked_achievements }}</div>
              <div class="stat-label">解锁成就</div>
            </div>
          </div>
        </el-col>
        <el-col :span="6">
          <div class="stat-card">
            <div class="stat-icon category"><el-icon><StarFilled /></el-icon></div>
            <div class="stat-info">
              <div class="stat-value">{{ getCategoryName(dashboard.favorite_category) }}</div>
              <div class="stat-label">最爱分类</div>
            </div>
          </div>
        </el-col>
      </el-row>
    </div>

    <!-- 快捷导航 -->
    <div class="quick-nav">
      <el-button @click="$router.push('/games/leaderboard')" type="primary" plain>
        <el-icon><Trophy /></el-icon>
        游戏排行榜
      </el-button>
      <el-button @click="$router.push('/games/history')" type="success" plain>
        <el-icon><Document /></el-icon>
        游戏历史
      </el-button>
    </div>

    <!-- 分类导航 -->
    <div class="category-tabs">
      <el-tabs v-model="activeCategory" @tab-change="fetchGames">
        <el-tab-pane label="全部游戏" name="all"></el-tab-pane>
        <el-tab-pane label="🧠 记忆训练" name="memory"></el-tab-pane>
        <el-tab-pane label="👁️ 注意力训练" name="attention"></el-tab-pane>
        <el-tab-pane label="🧩 逻辑推理" name="logic"></el-tab-pane>
        <el-tab-pane label="🎮 休闲解压" name="relax"></el-tab-pane>
      </el-tabs>
    </div>

    <!-- 游戏列表 -->
    <div class="games-grid" v-loading="loading">
      <div 
        v-for="game in games" 
        :key="game.id" 
        class="game-card"
        @click="playGame(game)"
      >
        <div class="game-icon">{{ game.icon }}</div>
        <div class="game-info">
          <h3 class="game-name">{{ game.name }}</h3>
          <p class="game-desc">{{ game.description }}</p>
          <div class="game-meta">
            <el-tag size="small" :type="getDifficultyType(game.difficulty)">
              难度: {{ '★'.repeat(game.difficulty) }}
            </el-tag>
            <span v-if="game.user_stats" class="game-plays">
              {{ game.user_stats.total_plays }}次
            </span>
          </div>
          <div v-if="game.user_stats" class="game-stats">
            <span class="best-score">最高: {{ game.user_stats.best_score }}</span>
            <span class="avg-score">平均: {{ game.user_stats.avg_score.toFixed(0) }}</span>
          </div>
        </div>
        <div class="game-hover">
          <el-button type="primary" size="large" round>开始游戏</el-button>
        </div>
      </div>

      <!-- 空状态 -->
      <el-empty v-if="!loading && games.length === 0" description="暂无游戏" />
    </div>

    <!-- 我的成就 -->
    <div class="achievements-section" v-if="myAchievements.length > 0">
      <h2 class="section-title">🏆 我的成就</h2>
      <div class="achievements-grid">
        <div v-for="ach in myAchievements" :key="ach.id" class="achievement-card unlocked">
          <div class="ach-icon">{{ ach.achievement.icon }}</div>
          <div class="ach-name">{{ ach.achievement.name }}</div>
          <div class="ach-desc">{{ ach.achievement.description }}</div>
          <div class="ach-date">{{ formatDate(ach.unlocked_at) }}</div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onActivated } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Trophy, Timer, Medal, StarFilled, Document } from '@element-plus/icons-vue'
import { getGames, getDashboard, getMyAchievements } from '@/api/games'
import dayjs from 'dayjs'

const router = useRouter()
const loading = ref(false)
const activeCategory = ref('all')
const games = ref([])
const dashboard = ref({
  total_games_played: 0,
  total_play_time: 0,
  unlocked_achievements: 0,
  favorite_category: null
})
const myAchievements = ref([])

const fetchGames = async () => {
  loading.value = true
  try {
    const category = activeCategory.value === 'all' ? null : activeCategory.value
    const res = await getGames(category)
    games.value = res.games
  } catch (error) {
    ElMessage.error('获取游戏列表失败')
  } finally {
    loading.value = false
  }
}

const fetchDashboard = async () => {
  try {
    dashboard.value = await getDashboard()
  } catch (error) {
    console.error('获取仪表板数据失败:', error)
  }
}

const fetchMyAchievements = async () => {
  try {
    const res = await getMyAchievements()
    myAchievements.value = res.slice(0, 6) // 只显示最新6个
  } catch (error) {
    console.error('获取成就失败:', error)
  }
}

const refreshData = () => {
  fetchGames()
  fetchDashboard()
  fetchMyAchievements()
}

const playGame = (game) => {
  router.push(`/games/${game.slug}`)
}

const getCategoryName = (category) => {
  const map = {
    memory: '记忆训练',
    attention: '注意力训练',
    logic: '逻辑推理',
    relax: '休闲解压'
  }
  return map[category] || '-'
}

const getDifficultyType = (difficulty) => {
  if (difficulty <= 2) return 'success'
  if (difficulty <= 3) return 'warning'
  return 'danger'
}

const formatTime = (seconds) => {
  if (!seconds) return '0分钟'
  const minutes = Math.floor(seconds / 60)
  if (minutes < 60) return `${minutes}分钟`
  const hours = Math.floor(minutes / 60)
  return `${hours}小时${minutes % 60}分钟`
}

const formatDate = (date) => {
  return dayjs(date).format('YYYY-MM-DD')
}

onMounted(() => {
  refreshData()
})

// 当组件被激活时（从其他页面返回），刷新数据
onActivated(() => {
  refreshData()
})
</script>

<style lang="scss" scoped>
.game-center {
  padding: 20px;
  max-width: 1400px;
  margin: 0 auto;
}

.stats-overview {
  margin-bottom: 30px;
}

.stat-card {
  background: white;
  border-radius: 16px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  transition: transform 0.3s;

  &:hover {
    transform: translateY(-4px);
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.12);
  }

  .stat-icon {
    width: 56px;
    height: 56px;
    border-radius: 14px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 28px;

    &.games { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; }
    &.time { background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); color: white; }
    &.achievements { background: linear-gradient(135deg, #ffd89b 0%, #19547b 100%); color: white; }
    &.category { background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%); color: #333; }
  }

  .stat-value {
    font-size: 28px;
    font-weight: bold;
    color: #303133;
  }

  .stat-label {
    color: #909399;
    font-size: 14px;
    margin-top: 4px;
  }
}

.category-tabs {
  background: white;
  border-radius: 16px;
  padding: 20px 24px 0;
  margin-bottom: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);

  :deep(.el-tabs__item) {
    font-size: 16px;
    font-weight: 500;
  }
}

.games-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 20px;
  margin-bottom: 40px;
}

.game-card {
  background: white;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  cursor: pointer;
  transition: all 0.3s;
  position: relative;
  overflow: hidden;

  &:hover {
    transform: translateY(-8px);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);

    .game-hover {
      opacity: 1;
    }
  }

  .game-icon {
    font-size: 56px;
    text-align: center;
    margin-bottom: 16px;
  }

  .game-name {
    font-size: 20px;
    font-weight: bold;
    margin: 0 0 8px;
    color: #303133;
    text-align: center;
  }

  .game-desc {
    font-size: 14px;
    color: #606266;
    margin: 0 0 12px;
    text-align: center;
    line-height: 1.6;
    min-height: 40px;
  }

  .game-meta {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 12px;
    margin-bottom: 8px;

    .game-plays {
      font-size: 12px;
      color: #909399;
    }
  }

  .game-stats {
    display: flex;
    justify-content: space-around;
    padding-top: 12px;
    border-top: 1px solid #ebeef5;
    font-size: 13px;

    .best-score, .avg-score {
      color: #606266;
    }
  }

  .game-hover {
    position: absolute;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: rgba(0, 0, 0, 0.75);
    display: flex;
    align-items: center;
    justify-content: center;
    opacity: 0;
    transition: opacity 0.3s;
  }
}

.achievements-section {
  background: white;
  border-radius: 16px;
  padding: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);

  .section-title {
    font-size: 22px;
    margin: 0 0 20px;
    color: #303133;
  }
}

.quick-nav {
  margin: 20px 0;
  display: flex;
  gap: 12px;
  justify-content: center;

  .el-button {
    padding: 12px 24px;
  }
}

.achievements-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(180px, 1fr));
  gap: 16px;
}

.achievement-card {
  background: #f5f7fa;
  border-radius: 12px;
  padding: 16px;
  text-align: center;
  transition: transform 0.3s;

  &.unlocked {
    background: linear-gradient(135deg, #ffecd2 0%, #fcb69f 100%);
    
    &:hover {
      transform: scale(1.05);
    }
  }

  .ach-icon {
    font-size: 40px;
    margin-bottom: 8px;
  }

  .ach-name {
    font-weight: bold;
    font-size: 15px;
    margin-bottom: 4px;
    color: #303133;
  }

  .ach-desc {
    font-size: 12px;
    color: #606266;
    margin-bottom: 4px;
  }

  .ach-date {
    font-size: 11px;
    color: #909399;
  }
}
</style>
