<template>
  <div class="schulte-grid-game">
    <div class="game-header">
      <el-button @click="goBack" text><el-icon><ArrowLeft /></el-icon> 返回</el-button>
      <h1>🎯 舒尔特方格</h1>
      <div class="game-info">
        <span class="timer">⏱️ {{ formatTime(elapsedTime) }}</span>
        <span class="current">当前: {{ currentNumber }}</span>
        <span class="level">关卡: {{ level }}</span>
      </div>
    </div>

    <!-- 开始面板 -->
    <div class="game-status" v-if="!gameStarted">
      <div class="start-panel">
        <h2>舒尔特方格训练</h2>
        <p class="desc">按顺序点击1-{{ gridSize * gridSize }}，越快越好！</p>
        <div class="difficulty-options">
          <el-radio-group v-model="gridSize" size="large">
            <el-radio-button :value="3">3x3</el-radio-button>
            <el-radio-button :value="4">4x4</el-radio-button>
            <el-radio-button :value="5">5x5</el-radio-button>
          </el-radio-group>
        </div>
        <el-button type="primary" size="large" @click="startGame" class="start-btn">
          开始训练
        </el-button>
      </div>
    </div>

    <!-- 游戏面板 -->
    <div v-else class="game-board">
      <div 
        class="grid-container"
        :style="{ 
          gridTemplateColumns: `repeat(${gridSize}, 1fr)`,
          gridTemplateRows: `repeat(${gridSize}, 1fr)`
        }"
      >
        <div 
          v-for="(number, index) in numbers" 
          :key="index"
          class="grid-cell"
          :class="{ 
            clicked: clickedNumbers.includes(number),
            correct: number === currentNumber - 1
          }"
          @click="clickNumber(number)"
        >
          {{ number }}
        </div>
      </div>
    </div>

    <!-- 结果对话框 -->
    <el-dialog v-model="showResult" title="完成！" width="400px" :close-on-click-modal="false">
      <div class="result-panel">
        <div class="result-icon">{{ getResultIcon() }}</div>
        <div class="result-stats">
          <p class="result-time">用时: <strong>{{ formatTime(elapsedTime) }}</strong></p>
          <p class="result-score">得分: <strong>{{ score }}</strong></p>
          <p class="result-rating">评价: <strong>{{ getRating() }}</strong></p>
        </div>
      </div>
      <template #footer>
        <el-button @click="nextLevel">下一关</el-button>
        <el-button type="primary" @click="showResult = false; startGame()">重新挑战</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { submitGameRecord } from '@/api/games'

const router = useRouter()
const gridSize = ref(3)
const gameStarted = ref(false)
const numbers = ref([])
const currentNumber = ref(1)
const clickedNumbers = ref([])
const elapsedTime = ref(0)
const timer = ref(null)
const showResult = ref(false)
const score = ref(0)
const level = ref(1)
const isPlaying = ref(false)
const gameStartTime = ref(null)

const startGame = () => {
  const totalNumbers = gridSize.value * gridSize.value
  numbers.value = Array.from({ length: totalNumbers }, (_, i) => i + 1)
    .sort(() => Math.random() - 0.5)

  gameStarted.value = true
  isPlaying.value = true
  currentNumber.value = 1
  clickedNumbers.value = []
  elapsedTime.value = 0
  showResult.value = false
  gameStartTime.value = Date.now()

  if (timer.value) clearInterval(timer.value)
  timer.value = setInterval(() => {
    elapsedTime.value++
  }, 1000)
}

const clickNumber = (number) => {
  if (clickedNumbers.value.includes(number)) return

  if (number === currentNumber.value) {
    clickedNumbers.value.push(number)
    currentNumber.value++

    if (currentNumber.value > gridSize.value * gridSize.value) {
      gameOver()
    }
  } else {
    ElMessage.error('请按顺序点击！')
  }
}

const gameOver = () => {
  if (timer.value) {
    clearInterval(timer.value)
    timer.value = null
  }

  // 计算得分 (基于时间和难度)
  const baseScore = gridSize.value * 100
  const timeBonus = Math.max(0, 1000 - elapsedTime.value * 10)
  score.value = baseScore + timeBonus

  showResult.value = true
  isPlaying.value = false
  submitRecord()
}

const submitRecord = async () => {
  if (score.value === 0 && elapsedTime.value === 0) return
  
  try {
    await submitGameRecord(3, {  // game_id: 3 (舒尔特方格)
      score: score.value,
      level_reached: level.value,
      time_spent: elapsedTime.value,
      game_data: {
        grid_size: gridSize.value,
        level: level.value,
        completed: !isPlaying.value
      }
    })
    isPlaying.value = false
  } catch (error) {
    console.error('提交记录失败:', error)
  }
}

const nextLevel = () => {
  level.value++
  if (gridSize.value < 5) {
    gridSize.value++
  }
  showResult.value = false
  startGame()
}

const getRating = () => {
  const totalCells = gridSize.value * gridSize.value
  const avgTime = elapsedTime.value / totalCells

  if (avgTime < 0.8) return '神速！⚡'
  if (avgTime < 1.2) return '优秀！🌟'
  if (avgTime < 1.8) return '良好！👍'
  if (avgTime < 2.5) return '及格！✓'
  return '加油！💪'
}

const getResultIcon = () => {
  const avgTime = elapsedTime.value / (gridSize.value * gridSize.value)
  if (avgTime < 0.8) return '🏆'
  if (avgTime < 1.2) return '🎖️'
  if (avgTime < 1.8) return '🎯'
  return '💪'
}

const formatTime = (seconds) => {
  return `${seconds.toFixed(1)}秒`
}

const goBack = async () => {
  if (isPlaying.value && elapsedTime.value > 0) {
    if (timer.value) {
      clearInterval(timer.value)
    }
    await submitRecord()
  }
  router.push('/games')
}

onUnmounted(() => {
  if (timer.value) clearInterval(timer.value)
})
</script>

<style lang="scss" scoped>
.schulte-grid-game {
  min-height: 100vh;
  background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%);
  padding: 20px;
}

.game-header {
  text-align: center;
  color: white;
  margin-bottom: 30px;

  h1 {
    font-size: 36px;
    margin: 10px 0;
  }

  .game-info {
    display: flex;
    justify-content: center;
    gap: 30px;
    font-size: 18px;
    margin-top: 15px;

    span {
      background: rgba(255, 255, 255, 0.3);
      padding: 8px 16px;
      border-radius: 20px;
      backdrop-filter: blur(10px);
    }
  }
}

.game-status {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 400px;
}

.start-panel {
  background: white;
  border-radius: 20px;
  padding: 40px;
  text-align: center;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);

  h2 {
    margin: 0 0 10px;
    color: #303133;
  }

  .desc {
    color: #606266;
    margin-bottom: 20px;
  }

  .difficulty-options {
    display: flex;
    justify-content: center;
    margin-bottom: 24px;
  }

  .start-btn {
    min-width: 160px;
  }
}

.game-board {
  display: flex;
  justify-content: center;
  align-items: center;
  padding: 20px;
}

.grid-container {
  display: grid;
  gap: 10px;
  background: white;
  padding: 20px;
  border-radius: 20px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
  width: fit-content;
  max-width: 600px;
  aspect-ratio: 1;
}

.grid-cell {
  aspect-ratio: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 36px;
  font-weight: bold;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
  border-radius: 12px;
  cursor: pointer;
  transition: all 0.3s;
  user-select: none;
  min-width: 60px;

  &:hover:not(.clicked) {
    transform: scale(1.05);
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
  }

  &.clicked {
    background: #e0e0e0;
    color: #999;
    cursor: not-allowed;
  }

  &.correct {
    background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
    animation: pulse 0.5s ease;
  }

  &:active:not(.clicked) {
    transform: scale(0.95);
  }
}

@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.1); }
}

.result-panel {
  text-align: center;

  .result-icon {
    font-size: 80px;
    margin-bottom: 20px;
  }

  .result-stats {
    font-size: 16px;

    p {
      margin: 10px 0;
      color: #606266;

      strong {
        color: #303133;
        font-size: 20px;
      }
    }

    .result-time strong { color: #409eff; }
    .result-score strong { color: #67c23a; }
    .result-rating strong { color: #e6a23c; }
  }
}
</style>
