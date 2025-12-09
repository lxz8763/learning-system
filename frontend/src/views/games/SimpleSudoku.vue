<template>
  <div class="sudoku-game">
    <div class="game-header">
      <el-button @click="goBack" text><el-icon><ArrowLeft /></el-icon> 返回</el-button>
      <h1>🧩 简易数独</h1>
      <div class="game-info">
        <span class="timer">⏱️ {{ formatTime(elapsedTime) }}</span>
        <span class="errors">❌ 错误: {{ errors }}</span>
      </div>
    </div>

    <!-- 开始界面 -->
    <div class="game-status" v-if="!gameStarted">
      <div class="start-panel">
        <h2>数独挑战</h2>
        <p class="desc">填入数字，使每行、每列、每宫都不重复</p>
        <div class="difficulty-options">
          <el-radio-group v-model="gridSize" size="large">
            <el-radio-button :value="4">4x4 数独</el-radio-button>
            <el-radio-button :value="6">6x6 数独</el-radio-button>
          </el-radio-group>
        </div>
        <el-button type="primary" size="large" @click="startGame" class="start-btn">
          开始游戏
        </el-button>
      </div>
    </div>

    <!-- 游戏界面 -->
    <div v-else class="game-container">
      <div class="sudoku-board" :class="`size-${gridSize}`">
        <div v-for="(cell, index) in board" :key="index"
             class="sudoku-cell"
             :class="{ 
               fixed: cell.fixed, 
               selected: selectedCell === index,
               error: cell.error,
               same: !cell.fixed && selectedCell !== null && board[selectedCell].value && cell.value === board[selectedCell].value
             }"
             @click="selectCell(index)">
          {{ cell.value || '' }}
        </div>
      </div>

      <div class="number-pad">
        <button v-for="n in gridSize" :key="n"
                @click="fillNumber(n)"
                class="num-btn">
          {{ n }}
        </button>
        <button @click="fillNumber(0)" class="num-btn clear">清除</button>
        <button @click="checkSolution" class="num-btn check">检查</button>
      </div>

      <div class="game-actions">
        <el-button @click="showHint">提示</el-button>
        <el-button @click="restartGame">重新开始</el-button>
      </div>
    </div>

    <!-- 完成对话框 -->
    <el-dialog v-model="showWin" title="恭喜完成！" width="400px">
      <div class="win-content">
        <div class="win-icon">🎉</div>
        <p class="win-time">用时: {{ formatTime(elapsedTime) }}</p>
        <p class="win-errors">错误次数: {{ errors }}</p>
        <p class="win-score">得分: {{ score }}</p>
      </div>
      <template #footer>
        <el-button @click="restartGame">再玩一次</el-button>
        <el-button type="primary" @click="goBack">返回大厅</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { submitGameRecord } from '@/api/games'

const router = useRouter()
const gridSize = ref(4)
const gameStarted = ref(false)
const board = ref([])
const solution = ref([])
const selectedCell = ref(null)
const elapsedTime = ref(0)
const timer = ref(null)
const errors = ref(0)
const showWin = ref(false)
const score = ref(0)
const isPlaying = ref(false)
const gameStartTime = ref(null)

const startGame = () => {
  gameStarted.value = true
  isPlaying.value = true
  gameStartTime.value = Date.now()
  errors.value = 0
  elapsedTime.value = 0
  selectedCell.value = null
  
  generatePuzzle()
  
  if (timer.value) clearInterval(timer.value)
  timer.value = setInterval(() => {
    elapsedTime.value++
  }, 1000)
}

const generatePuzzle = () => {
  const size = gridSize.value
  const boxRows = size === 4 ? 2 : 2
  const boxCols = size === 4 ? 2 : 3

  // 生成完整的解决方案
  solution.value = generateSolution(size, boxRows, boxCols)
  
  // 创建谜题（移除一些数字）
  board.value = []
  const cellsToRemove = size === 4 ? 8 : 18 // 移除的单元格数量
  
  for (let i = 0; i < size * size; i++) {
    board.value.push({
      value: solution.value[i],
      fixed: true,
      error: false
    })
  }

  // 随机移除一些数字
  const indices = Array.from({ length: size * size }, (_, i) => i)
  for (let i = 0; i < cellsToRemove; i++) {
    const randomIndex = Math.floor(Math.random() * indices.length)
    const cellIndex = indices.splice(randomIndex, 1)[0]
    board.value[cellIndex].value = 0
    board.value[cellIndex].fixed = false
  }
}

const generateSolution = (size, boxRows, boxCols) => {
  const grid = Array(size * size).fill(0)
  fillGrid(grid, size, boxRows, boxCols, 0)
  return grid
}

const fillGrid = (grid, size, boxRows, boxCols, index) => {
  if (index === size * size) return true

  const numbers = Array.from({ length: size }, (_, i) => i + 1).sort(() => Math.random() - 0.5)
  
  for (const num of numbers) {
    if (isValid(grid, size, boxRows, boxCols, index, num)) {
      grid[index] = num
      if (fillGrid(grid, size, boxRows, boxCols, index + 1)) return true
      grid[index] = 0
    }
  }
  
  return false
}

const isValid = (grid, size, boxRows, boxCols, index, num) => {
  const row = Math.floor(index / size)
  const col = index % size

  // 检查行
  for (let c = 0; c < size; c++) {
    if (grid[row * size + c] === num) return false
  }

  // 检查列
  for (let r = 0; r < size; r++) {
    if (grid[r * size + col] === num) return false
  }

  // 检查宫
  const boxStartRow = Math.floor(row / boxRows) * boxRows
  const boxStartCol = Math.floor(col / boxCols) * boxCols
  for (let r = boxStartRow; r < boxStartRow + boxRows; r++) {
    for (let c = boxStartCol; c < boxStartCol + boxCols; c++) {
      if (grid[r * size + c] === num) return false
    }
  }

  return true
}

const selectCell = (index) => {
  if (!board.value[index].fixed) {
    selectedCell.value = index
  }
}

const fillNumber = (num) => {
  if (selectedCell.value === null || board.value[selectedCell.value].fixed) return

  board.value[selectedCell.value].value = num
  board.value[selectedCell.value].error = false

  if (num !== 0) {
    checkCell(selectedCell.value)
  }

  // 检查是否完成
  if (isCompleted()) {
    setTimeout(checkSolution, 300)
  }
}

const checkCell = (index) => {
  if (board.value[index].value === 0) return

  const size = gridSize.value
  const boxRows = size === 4 ? 2 : 2
  const boxCols = size === 4 ? 2 : 3
  const row = Math.floor(index / size)
  const col = index % size
  const value = board.value[index].value

  // 检查行列宫是否有重复
  for (let i = 0; i < size * size; i++) {
    if (i === index) continue
    const r = Math.floor(i / size)
    const c = i % size

    if ((r === row || c === col) && board.value[i].value === value) {
      board.value[index].error = true
      errors.value++
      return
    }

    const boxStartRow = Math.floor(row / boxRows) * boxRows
    const boxStartCol = Math.floor(col / boxCols) * boxCols
    const cellBoxStartRow = Math.floor(r / boxRows) * boxRows
    const cellBoxStartCol = Math.floor(c / boxCols) * boxCols

    if (boxStartRow === cellBoxStartRow && boxStartCol === cellBoxStartCol && board.value[i].value === value) {
      board.value[index].error = true
      errors.value++
      return
    }
  }
}

const isCompleted = () => {
  return board.value.every(cell => cell.value !== 0)
}

const checkSolution = () => {
  const isCorrect = board.value.every((cell, index) => cell.value === solution.value[index])
  
  if (isCorrect) {
    if (timer.value) {
      clearInterval(timer.value)
    }
    
    // 计算得分
    const baseScore = gridSize.value === 4 ? 1000 : 2000
    const timePenalty = Math.floor(elapsedTime.value / 10) * 5
    const errorPenalty = errors.value * 20
    score.value = Math.max(100, baseScore - timePenalty - errorPenalty)
    
    showWin.value = true
    isPlaying.value = false
    saveResult(true)
  } else {
    ElMessage.error('还有错误，请仔细检查')
  }
}

const showHint = () => {
  // 找到第一个空白且正确的格子并填入
  for (let i = 0; i < board.value.length; i++) {
    if (!board.value[i].fixed && board.value[i].value === 0) {
      board.value[i].value = solution.value[i]
      selectedCell.value = i
      errors.value++
      ElMessage.info('已为您填入一个数字')
      return
    }
  }
  ElMessage.info('没有可提示的位置')
}

const restartGame = async () => {
  if (isPlaying.value && elapsedTime.value > 0) {
    await saveResult(false)
  }
  startGame()
}

const saveResult = async (completed) => {
  if (elapsedTime.value === 0) return

  const timeSpent = gameStartTime.value ? Math.floor((Date.now() - gameStartTime.value) / 1000) : elapsedTime.value

  try {
    await submitGameRecord(8, {  // game_id: 8 (简易数独)
      score: score.value,
      level_reached: gridSize.value === 4 ? 1 : 2,
      time_spent: timeSpent,
      game_data: {
        grid_size: gridSize.value,
        errors: errors.value,
        completed
      }
    })
    isPlaying.value = false
  } catch (error) {
    console.error('提交记录失败:', error)
  }
}

const formatTime = (seconds) => {
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
}

const goBack = async () => {
  if (isPlaying.value && elapsedTime.value > 0) {
    if (timer.value) {
      clearInterval(timer.value)
    }
    await saveResult(false)
  }
  router.push('/games')
}

onUnmounted(() => {
  if (timer.value) {
    clearInterval(timer.value)
  }
})
</script>

<style lang="scss" scoped>
.sudoku-game {
  min-height: 100vh;
  background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%);
  padding: 20px;
}

.game-header {
  text-align: center;
  color: #303133;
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
      background: rgba(255, 255, 255, 0.8);
      padding: 8px 16px;
      border-radius: 20px;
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

.game-container {
  max-width: 600px;
  margin: 0 auto;
}

.sudoku-board {
  display: grid;
  gap: 2px;
  background: #303133;
  padding: 2px;
  border-radius: 10px;
  margin-bottom: 30px;

  &.size-4 {
    grid-template-columns: repeat(4, 1fr);
    
    .sudoku-cell {
      &:nth-child(4n+1) { border-left: 3px solid #303133; }
      &:nth-child(4n) { border-right: 3px solid #303133; }
      &:nth-child(-n+4) { border-top: 3px solid #303133; }
      &:nth-child(n+13) { border-bottom: 3px solid #303133; }
      &:nth-child(2n+1):nth-child(-n+8) { border-right: 3px solid #303133; }
      &:nth-child(n+9) { border-top: 3px solid #303133; }
    }
  }

  &.size-6 {
    grid-template-columns: repeat(6, 1fr);
    
    .sudoku-cell {
      font-size: 20px;
      
      &:nth-child(6n+1) { border-left: 3px solid #303133; }
      &:nth-child(6n) { border-right: 3px solid #303133; }
      &:nth-child(-n+6) { border-top: 3px solid #303133; }
      &:nth-child(n+31) { border-bottom: 3px solid #303133; }
      &:nth-child(3n+1):nth-child(-n+18) { border-right: 3px solid #303133; }
      &:nth-child(n+13):nth-child(-n+24) { border-top: 3px solid #303133; }
    }
  }

  .sudoku-cell {
    aspect-ratio: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    background: white;
    font-size: 28px;
    font-weight: bold;
    color: #303133;
    cursor: pointer;
    transition: all 0.2s;

    &.fixed {
      background: #f5f7fa;
      color: #303133;
      cursor: default;
    }

    &.selected {
      background: #ecf5ff;
      border: 2px solid #409eff;
    }

    &.error {
      background: #fef0f0;
      color: #f56c6c;
    }

    &.same {
      background: #f0f9ff;
    }

    &:not(.fixed):hover {
      background: #f5f7fa;
    }
  }
}

.number-pad {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 10px;
  margin-bottom: 20px;

  .num-btn {
    height: 50px;
    font-size: 24px;
    font-weight: bold;
    border: none;
    border-radius: 10px;
    background: #409eff;
    color: white;
    cursor: pointer;
    transition: all 0.2s;

    &:hover {
      background: #66b1ff;
      transform: translateY(-2px);
    }

    &.clear {
      background: #f56c6c;
      grid-column: span 2;
    }

    &.check {
      background: #67c23a;
      grid-column: span 2;
    }
  }
}

.game-actions {
  display: flex;
  justify-content: center;
  gap: 15px;
}

.win-content {
  text-align: center;

  .win-icon {
    font-size: 80px;
    margin-bottom: 20px;
  }

  p {
    font-size: 18px;
    margin: 10px 0;
    color: #606266;

    strong {
      color: #303133;
    }
  }

  .win-score {
    font-size: 24px;
    font-weight: bold;
    color: #67c23a;
    margin-top: 15px;
  }
}
</style>
