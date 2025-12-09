<template>
  <div class="color-fill-game">
    <div class="game-header">
      <el-button @click="goBack" text><el-icon><ArrowLeft /></el-icon> 返回</el-button>
      <h1>🎨 颜色填充</h1>
      <div class="game-info">
        <span class="moves">剩余步数: {{ remainingMoves }}</span>
        <span class="progress">{{ filledCells }}/{{ totalCells }}</span>
      </div>
    </div>

    <div class="game-container">
      <!-- 颜色选择器 -->
      <div class="color-palette">
        <div 
          v-for="color in colors"
          :key="color"
          class="color-btn"
          :class="{ active: selectedColor === color }"
          :style="{ background: color }"
          @click="fillColor(color)"
        ></div>
      </div>

      <!-- 游戏网格 -->
      <div class="game-grid" :style="gridStyle">
        <div 
          v-for="(cell, index) in grid"
          :key="index"
          class="grid-cell"
          :style="{ background: cell.color }"
          :class="{ filled: cell.filled }"
        ></div>
      </div>

      <div class="game-controls">
        <el-button @click="restartGame" size="large">重新开始</el-button>
        <el-select v-model="difficulty" @change="restartGame" size="large" style="width: 150px;">
          <el-option label="简单 (8x8)" value="easy"></el-option>
          <el-option label="中等 (12x12)" value="medium"></el-option>
          <el-option label="困难 (16x16)" value="hard"></el-option>
        </el-select>
      </div>
    </div>

    <!-- 胜利对话框 -->
    <el-dialog v-model="showWin" title="恭喜！" width="400px" :close-on-click-modal="false">
      <div class="win-panel">
        <div class="win-icon">🎉</div>
        <p>你成功填满了所有颜色！</p>
        <p class="win-stats">使用了 {{ maxMoves - remainingMoves }} 步</p>
        <p class="win-score">得分: {{ score }}</p>
      </div>
      <template #footer>
        <el-button @click="restartGame">再玩一次</el-button>
        <el-button type="primary" @click="goBack">返回大厅</el-button>
      </template>
    </el-dialog>

    <!-- 失败对话框 -->
    <el-dialog v-model="showLose" title="游戏结束" width="400px" :close-on-click-modal="false">
      <div class="lose-panel">
        <div class="lose-icon">😅</div>
        <p>步数用完了！</p>
        <p class="lose-stats">完成度: {{ Math.floor(filledCells / totalCells * 100) }}%</p>
      </div>
      <template #footer>
        <el-button @click="restartGame">再试一次</el-button>
        <el-button type="primary" @click="goBack">返回大厅</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowLeft } from '@element-plus/icons-vue'
import { submitGameRecord } from '@/api/games'

const router = useRouter()
const difficulty = ref('medium')
const grid = ref([])
const selectedColor = ref('')
const remainingMoves = ref(0)
const maxMoves = ref(0)
const showWin = ref(false)
const showLose = ref(false)
const score = ref(0)
const isPlaying = ref(false)
const gameStartTime = ref(null)

const colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#FFA07A', '#98D8C8', '#F7DC6F']

const gridSizes = {
  easy: 8,
  medium: 12,
  hard: 16
}

const gridSize = computed(() => gridSizes[difficulty.value])
const totalCells = computed(() => gridSize.value * gridSize.value)
const filledCells = computed(() => grid.value.filter(c => c.filled).length)

const gridStyle = computed(() => ({
  gridTemplateColumns: `repeat(${gridSize.value}, 1fr)`,
  gridTemplateRows: `repeat(${gridSize.value}, 1fr)`
}))

const initGame = () => {
  const size = gridSize.value
  grid.value = []
  
  // 生成随机网格
  for (let i = 0; i < size * size; i++) {
    grid.value.push({
      color: colors[Math.floor(Math.random() * colors.length)],
      filled: false
    })
  }

  // 设置初始步数
  maxMoves.value = Math.floor(size * size * 0.4)
  remainingMoves.value = maxMoves.value
  selectedColor.value = ''
  showWin.value = false
  showLose.value = false
  score.value = 0
  isPlaying.value = true
  gameStartTime.value = Date.now()
}

const fillColor = (color) => {
  if (remainingMoves.value <= 0 || showWin.value || showLose.value) return
  
  selectedColor.value = color
  
  // 从左上角开始泛洪填充
  const startColor = grid.value[0].color
  if (startColor === color) return // 已经是这个颜色了
  
  floodFill(0, startColor, color)
  remainingMoves.value--
  
  // 标记已填充区域
  updateFilledStatus()
  
  // 计算得分
  calculateScore()
  
  // 检查胜利
  if (checkWin()) {
    showWin.value = true
    saveResult(true)
  } else if (remainingMoves.value === 0) {
    showLose.value = true
    saveResult(false)
  }
}

const floodFill = (index, oldColor, newColor) => {
  const size = gridSize.value
  const row = Math.floor(index / size)
  const col = index % size

  if (row < 0 || row >= size || col < 0 || col >= size) return
  if (grid.value[index].color !== oldColor) return

  grid.value[index].color = newColor

  // 递归填充相邻格子
  floodFill(index - size, oldColor, newColor) // 上
  floodFill(index + size, oldColor, newColor) // 下
  if (col > 0) floodFill(index - 1, oldColor, newColor) // 左
  if (col < size - 1) floodFill(index + 1, oldColor, newColor) // 右
}

const updateFilledStatus = () => {
  // 从左上角开始,标记所有相同颜色的连通区域
  const targetColor = grid.value[0].color
  const visited = new Set()
  
  const markFilled = (index) => {
    if (visited.has(index)) return
    
    const size = gridSize.value
    const row = Math.floor(index / size)
    const col = index % size
    
    if (row < 0 || row >= size || col < 0 || col >= size) return
    if (grid.value[index].color !== targetColor) return
    
    visited.add(index)
    grid.value[index].filled = true
    
    // 递归标记相邻格子
    markFilled(index - size) // 上
    markFilled(index + size) // 下
    if (col > 0) markFilled(index - 1) // 左
    if (col < size - 1) markFilled(index + 1) // 右
  }
  
  // 重置所有filled状态
  grid.value.forEach(cell => cell.filled = false)
  // 从左上角开始标记
  markFilled(0)
}

const checkWin = () => {
  // 检查是否所有格子都是同一种颜色
  const firstColor = grid.value[0].color
  return grid.value.every(cell => cell.color === firstColor)
}

const calculateScore = () => {
  const completion = filledCells.value / totalCells.value
  const efficiency = remainingMoves.value / maxMoves.value
  score.value = Math.floor(completion * 1000 + efficiency * 500)
}

const saveResult = async (won) => {
  if (!isPlaying.value) return
  
  const timeSpent = gameStartTime.value ? Math.floor((Date.now() - gameStartTime.value) / 1000) : 0
  
  try {
    await submitGameRecord(7, {  // game_id: 7 (颜色填充)
      score: score.value,
      level_reached: difficulty.value === 'easy' ? 1 : difficulty.value === 'medium' ? 2 : 3,
      time_spent: timeSpent,
      game_data: {
        difficulty: difficulty.value,
        moves_used: maxMoves.value - remainingMoves.value,
        completion: Math.floor(filledCells.value / totalCells.value * 100),
        won
      }
    })
    isPlaying.value = false
  } catch (error) {
    console.error('提交记录失败:', error)
  }
}

const restartGame = async () => {
  if (isPlaying.value && (maxMoves.value - remainingMoves.value) > 0) {
    calculateScore()
    await saveResult(false)
  }
  initGame()
}

const goBack = async () => {
  if (isPlaying.value && (maxMoves.value - remainingMoves.value) > 0) {
    calculateScore()
    await saveResult(false)
  }
  router.push('/games')
}

// 初始化
initGame()
</script>

<style lang="scss" scoped>
.color-fill-game {
  min-height: 100vh;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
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
      background: rgba(255, 255, 255, 0.2);
      padding: 8px 16px;
      border-radius: 20px;
      backdrop-filter: blur(10px);
    }
  }
}

.game-container {
  max-width: 700px;
  margin: 0 auto;
}

.color-palette {
  display: flex;
  justify-content: center;
  gap: 15px;
  margin-bottom: 30px;
}

.color-btn {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  cursor: pointer;
  transition: all 0.3s;
  border: 4px solid transparent;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);

  &:hover {
    transform: scale(1.1);
  }

  &.active {
    border-color: white;
    transform: scale(1.15);
    box-shadow: 0 6px 20px rgba(0, 0, 0, 0.3);
  }
}

.game-grid {
  display: grid;
  gap: 4px;
  background: white;
  padding: 10px;
  border-radius: 12px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.2);
  margin-bottom: 20px;
  aspect-ratio: 1;
}

.grid-cell {
  border-radius: 4px;
  transition: all 0.3s;

  &.filled {
    animation: fillPulse 0.3s ease;
  }
}

@keyframes fillPulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.05); }
}

.game-controls {
  display: flex;
  justify-content: center;
  gap: 15px;
}

.win-panel, .lose-panel {
  text-align: center;

  .win-icon, .lose-icon {
    font-size: 80px;
    margin-bottom: 20px;
  }

  p {
    font-size: 18px;
    color: #606266;
    margin: 10px 0;
  }

  .win-stats, .lose-stats {
    font-size: 16px;
    color: #909399;
  }

  .win-score {
    font-size: 24px;
    font-weight: bold;
    color: #67c23a;
  }
}
</style>
