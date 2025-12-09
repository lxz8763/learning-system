<template>
  <div class="leaderboard-page">
    <div class="page-header">
      <el-button @click="goBack" text><el-icon><ArrowLeft /></el-icon> 返回</el-button>
      <h1>🏆 游戏排行榜</h1>
    </div>

    <div class="leaderboard-container">
      <!-- 游戏选择 -->
      <div class="game-selector">
        <el-select v-model="selectedGameId" @change="loadLeaderboard" size="large" placeholder="选择游戏">
          <el-option
            v-for="game in games"
            :key="game.id"
            :label="game.name"
            :value="game.id"
          >
            <span>{{ game.icon }} {{ game.name }}</span>
          </el-option>
        </el-select>
      </div>

      <!-- 排行榜列表 -->
      <div class="leaderboard-list" v-loading="loading">
        <div class="leaderboard-card" v-for="(record, index) in leaderboard" :key="record.id"
             :class="{ 'my-record': record.is_current_user, [`rank-${index + 1}`]: index < 3 }">
          <div class="rank">
            <span class="rank-number" v-if="index >= 3">{{ index + 1 }}</span>
            <span class="rank-medal" v-else>{{ ['🥇', '🥈', '🥉'][index] }}</span>
          </div>
          
          <div class="user-info">
            <div class="avatar">
              <img v-if="record.user.avatar" :src="`http://localhost:8000${record.user.avatar}`" alt="avatar">
              <span v-else class="avatar-placeholder">{{ record.user.username[0].toUpperCase() }}</span>
            </div>
            <div class="username">
              {{ record.user.username }}
              <el-tag v-if="record.is_current_user" type="success" size="small">我</el-tag>
            </div>
          </div>

          <div class="stats">
            <div class="stat-item">
              <span class="label">得分</span>
              <span class="value score">{{ record.score }}</span>
            </div>
            <div class="stat-item">
              <span class="label">关卡</span>
              <span class="value">{{ record.level_reached }}</span>
            </div>
            <div class="stat-item">
              <span class="label">时间</span>
              <span class="value">{{ formatTime(record.time_spent) }}</span>
            </div>
          </div>

          <div class="record-date">
            {{ formatDate(record.created_at) }}
          </div>
        </div>

        <el-empty v-if="!loading && leaderboard.length === 0" description="暂无排行数据" />
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowLeft } from '@element-plus/icons-vue'
import { getGames, getLeaderboard } from '@/api/games'
import { ElMessage } from 'element-plus'
import dayjs from 'dayjs'

const router = useRouter()
const loading = ref(false)
const games = ref([])
const selectedGameId = ref(null)
const leaderboard = ref([])

const loadGames = async () => {
  try {
    const res = await getGames()
    games.value = res.games
    if (games.value.length > 0) {
      selectedGameId.value = games.value[0].id
      loadLeaderboard()
    }
  } catch (error) {
    ElMessage.error('获取游戏列表失败')
  }
}

const loadLeaderboard = async () => {
  if (!selectedGameId.value) return
  
  loading.value = true
  try {
    const res = await getLeaderboard(selectedGameId.value, 20)
    console.log('排行榜数据:', res)
    leaderboard.value = res || []
  } catch (error) {
    console.error('获取排行榜失败:', error)
    ElMessage.error('获取排行榜失败: ' + (error.message || '未知错误'))
    leaderboard.value = []
  } finally {
    loading.value = false
  }
}

const formatTime = (seconds) => {
  if (!seconds) return '-'
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${mins}分${secs}秒`
}

const formatDate = (date) => {
  return dayjs(date).format('MM-DD HH:mm')
}

const goBack = () => {
  router.push('/games')
}

onMounted(() => {
  loadGames()
})
</script>

<style lang="scss" scoped>
.leaderboard-page {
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

.leaderboard-container {
  max-width: 900px;
  margin: 0 auto;
}

.game-selector {
  margin-bottom: 30px;
  text-align: center;

  .el-select {
    width: 300px;
  }
}

.leaderboard-list {
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.leaderboard-card {
  background: white;
  border-radius: 15px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 20px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  transition: all 0.3s;

  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15);
  }

  &.my-record {
    border: 2px solid #67c23a;
    background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
  }

  &.rank-1 {
    background: linear-gradient(135deg, #fff9e6 0%, #ffe6b3 100%);
    border: 2px solid #ffd700;
  }

  &.rank-2 {
    background: linear-gradient(135deg, #f5f5f5 0%, #e8e8e8 100%);
    border: 2px solid #c0c0c0;
  }

  &.rank-3 {
    background: linear-gradient(135deg, #fff5e6 0%, #ffe0b3 100%);
    border: 2px solid #cd7f32;
  }

  .rank {
    flex-shrink: 0;
    width: 50px;
    text-align: center;

    .rank-number {
      font-size: 24px;
      font-weight: bold;
      color: #606266;
    }

    .rank-medal {
      font-size: 40px;
    }
  }

  .user-info {
    display: flex;
    align-items: center;
    gap: 12px;
    flex: 1;
    min-width: 0;

    .avatar {
      width: 50px;
      height: 50px;
      border-radius: 50%;
      overflow: hidden;
      flex-shrink: 0;
      background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
      display: flex;
      align-items: center;
      justify-content: center;

      img {
        width: 100%;
        height: 100%;
        object-fit: cover;
      }

      .avatar-placeholder {
        color: white;
        font-size: 24px;
        font-weight: bold;
      }
    }

    .username {
      font-size: 18px;
      font-weight: bold;
      color: #303133;
      display: flex;
      align-items: center;
      gap: 8px;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
  }

  .stats {
    display: flex;
    gap: 30px;
    flex-shrink: 0;

    .stat-item {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 4px;

      .label {
        font-size: 12px;
        color: #909399;
      }

      .value {
        font-size: 18px;
        font-weight: bold;
        color: #303133;

        &.score {
          color: #409eff;
          font-size: 20px;
        }
      }
    }
  }

  .record-date {
    flex-shrink: 0;
    font-size: 12px;
    color: #909399;
  }
}

@media (max-width: 768px) {
  .leaderboard-card {
    flex-direction: column;
    align-items: flex-start;

    .stats {
      width: 100%;
      justify-content: space-around;
    }
  }
}
</style>
