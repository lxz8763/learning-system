<template>
  <div class="sokoban-game">
    <div class="game-header">
      <el-button @click="goBack" text><el-icon><ArrowLeft /></el-icon> 返回</el-button>
      <h1>📦 推箱子</h1>
      <div class="game-info">
        <span class="level">关卡: {{ currentLevel }}</span>
        <span class="moves">步数: {{ moves }}</span>
        <span class="best">最佳: {{ bestMoves[currentLevel - 1] || '-' }}</span>
      </div>
    </div>

    <!-- 开始界面 -->
    <div class="game-status" v-if="!gameStarted">
      <div class="start-panel">
        <h2>推箱子挑战</h2>
        <p class="desc">将所有箱子推到目标位置</p>
        <p class="desc">使用方向键 ← ↑ → ↓ 移动</p>
        <div class="level-select">
          <h3>选择关卡</h3>
          <div class="level-grid">
            <button v-for="i in totalLevels" :key="i"
                    @click="selectLevel(i)"
                    class="level-btn"
                    :class="{ completed: completedLevels.includes(i) }">
              {{ i }}
              <span v-if="completedLevels.includes(i)" class="check">✓</span>
            </button>
          </div>
        </div>
        <el-button type="primary" size="large" @click="startGame" class="start-btn">
          开始游戏
        </el-button>
      </div>
    </div>

    <!-- 游戏界面 -->
    <div v-else class="game-container">
      <div class="game-board">
        <div v-for="(row, rowIndex) in board" :key="rowIndex" class="board-row">
          <div v-for="(cell, colIndex) in row" :key="colIndex"
               class="board-cell"
               :class="getCellClass(cell, rowIndex, colIndex)">
            <span class="cell-content">{{ getCellContent(cell, rowIndex, colIndex) }}</span>
          </div>
        </div>
      </div>

      <div class="game-controls">
        <div class="control-buttons">
          <button @click="move('up')" class="dir-btn">↑</button>
          <div class="dir-row">
            <button @click="move('left')" class="dir-btn">←</button>
            <button @click="move('down')" class="dir-btn">↓</button>
            <button @click="move('right')" class="dir-btn">→</button>
          </div>
        </div>
        <div class="action-buttons">
          <el-button @click="undoMove" :disabled="moveHistory.length === 0">
            ↶ 撤销
          </el-button>
          <el-button @click="resetLevel">重置关卡</el-button>
          <el-button @click="gameStarted = false">选择关卡</el-button>
        </div>
      </div>
    </div>

    <!-- 完成对话框 -->
    <el-dialog v-model="showWin" title="关卡完成！" width="400px">
      <div class="win-content">
        <div class="win-icon">🎉</div>
        <p class="win-moves">步数: {{ moves }}</p>
        <p v-if="isNewRecord" class="new-record">🏆 新记录！</p>
        <p class="win-score">得分: {{ levelScore }}</p>
      </div>
      <template #footer>
        <el-button @click="nextLevel" v-if="currentLevel < totalLevels">下一关</el-button>
        <el-button @click="resetLevel">重玩本关</el-button>
        <el-button type="primary" @click="gameStarted = false">选择关卡</el-button>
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
const gameStarted = ref(false)
const currentLevel = ref(1)
const totalLevels = ref(5)
const board = ref([])
const playerPos = ref({ row: 0, col: 0 })
const moves = ref(0)
const moveHistory = ref([])
const showWin = ref(false)
const levelScore = ref(0)
const isNewRecord = ref(false)
const completedLevels = ref([])
const bestMoves = ref([])
const totalScore = ref(0)
const isPlaying = ref(false)
const gameStartTime = ref(null)

// 关卡定义 (0: 空地, 1: 墙, 2: 目标点, 3: 箱子, 4: 玩家)
const levels = [
  // 关卡1 - 简单
  [
    [1, 1, 1, 1, 1],
    [1, 0, 0, 0, 1],
    [1, 0, 3, 2, 1],
    [1, 0, 4, 0, 1],
    [1, 1, 1, 1, 1]
  ],
  // 关卡2
  [
    [1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 1],
    [1, 0, 3, 0, 2, 1],
    [1, 0, 3, 0, 2, 1],
    [1, 0, 4, 0, 0, 1],
    [1, 1, 1, 1, 1, 1]
  ],
  // 关卡3
  [
    [1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 0, 0, 0, 1],
    [1, 0, 2, 3, 0, 0, 1],
    [1, 0, 0, 0, 3, 2, 1],
    [1, 0, 4, 0, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1]
  ],
  // 关卡4
  [
    [1, 1, 1, 1, 1, 1, 1],
    [1, 0, 0, 2, 0, 0, 1],
    [1, 0, 3, 0, 3, 0, 1],
    [1, 0, 2, 4, 2, 0, 1],
    [1, 0, 3, 0, 3, 0, 1],
    [1, 0, 0, 2, 0, 0, 1],
    [1, 1, 1, 1, 1, 1, 1]
  ],
  // 关卡5
  [
    [1, 1, 1, 1, 1, 1, 1, 1],
    [1, 2, 0, 0, 0, 0, 2, 1],
    [1, 0, 3, 0, 0, 3, 0, 1],
    [1, 0, 0, 0, 4, 0, 0, 1],
    [1, 0, 3, 0, 0, 3, 0, 1],
    [1, 2, 0, 0, 0, 0, 2, 1],
    [1, 1, 1, 1, 1, 1, 1, 1]
  ]
]

const selectLevel = (level) => {
  currentLevel.value = level
}

const startGame = () => {
  gameStarted.value = true
  isPlaying.value = true
  gameStartTime.value = Date.now()
  loadLevel(currentLevel.value)
}

const loadLevel = (level) => {
  const levelData = JSON.parse(JSON.stringify(levels[level - 1]))
  board.value = levelData
  moves.value = 0
  moveHistory.value = []
  
  // 找到玩家位置
  for (let row = 0; row < board.value.length; row++) {
    for (let col = 0; col < board.value[row].length; col++) {
      if (board.value[row][col] === 4) {
        playerPos.value = { row, col }
        board.value[row][col] = 0
        return
      }
    }
  }
}

const getCellClass = (cell, row, col) => {
  const classes = []
  
  if (cell === 1) classes.push('wall')
  else if (cell === 2) classes.push('target')
  else if (cell === 3) classes.push('box')
  else if (cell === 5) classes.push('box-on-target')
  
  if (row === playerPos.value.row && col === playerPos.value.col) {
    classes.push('player')
  }
  
  return classes.join(' ')
}

const getCellContent = (cell, row, col) => {
  if (row === playerPos.value.row && col === playerPos.value.col) return '🧑'
  if (cell === 1) return '🧱'
  if (cell === 3) return '📦'
  if (cell === 5) return '✅'
  if (cell === 2) return '⭕'
  return ''
}

const move = (direction) => {
  const directions = {
    up: { row: -1, col: 0 },
    down: { row: 1, col: 0 },
    left: { row: 0, col: -1 },
    right: { row: 0, col: 1 }
  }
  
  const dir = directions[direction]
  const newRow = playerPos.value.row + dir.row
  const newCol = playerPos.value.col + dir.col
  
  // 检查边界和墙
  if (!isValidPosition(newRow, newCol) || board.value[newRow][newCol] === 1) {
    return
  }
  
  // 检查是否推箱子
  if (board.value[newRow][newCol] === 3 || board.value[newRow][newCol] === 5) {
    const boxNewRow = newRow + dir.row
    const boxNewCol = newCol + dir.col
    
    // 检查箱子能否移动
    if (!isValidPosition(boxNewRow, boxNewCol) || 
        board.value[boxNewRow][boxNewCol] === 1 ||
        board.value[boxNewRow][boxNewCol] === 3 ||
        board.value[boxNewRow][boxNewCol] === 5) {
      return
    }
    
    // 保存状态用于撤销
    saveState()
    
    // 移动箱子
    const wasOnTarget = board.value[newRow][newCol] === 5
    board.value[newRow][newCol] = wasOnTarget ? 2 : 0
    
    if (board.value[boxNewRow][boxNewCol] === 2) {
      board.value[boxNewRow][boxNewCol] = 5 // 箱子在目标上
    } else {
      board.value[boxNewRow][boxNewCol] = 3
    }
  } else {
    saveState()
  }
  
  // 移动玩家
  playerPos.value = { row: newRow, col: newCol }
  moves.value++
  
  // 检查是否完成
  if (checkWin()) {
    completeLevel()
  }
}

const isValidPosition = (row, col) => {
  return row >= 0 && row < board.value.length && 
         col >= 0 && col < board.value[0].length
}

const saveState = () => {
  moveHistory.value.push({
    board: JSON.parse(JSON.stringify(board.value)),
    playerPos: { ...playerPos.value },
    moves: moves.value
  })
}

const undoMove = () => {
  if (moveHistory.value.length === 0) return
  
  const lastState = moveHistory.value.pop()
  board.value = lastState.board
  playerPos.value = lastState.playerPos
  moves.value = lastState.moves
}

const checkWin = () => {
  for (let row of board.value) {
    for (let cell of row) {
      if (cell === 3) return false // 还有箱子不在目标上
    }
  }
  return true
}

const completeLevel = () => {
  isNewRecord.value = false
  
  if (!bestMoves.value[currentLevel.value - 1] || moves.value < bestMoves.value[currentLevel.value - 1]) {
    bestMoves.value[currentLevel.value - 1] = moves.value
    isNewRecord.value = true
    localStorage.setItem('sokoban-best-moves', JSON.stringify(bestMoves.value))
  }
  
  if (!completedLevels.value.includes(currentLevel.value)) {
    completedLevels.value.push(currentLevel.value)
    localStorage.setItem('sokoban-completed', JSON.stringify(completedLevels.value))
  }
  
  // 计算得分
  const baseScore = 1000
  const moveBonus = Math.max(0, 200 - moves.value * 10)
  levelScore.value = baseScore + moveBonus
  totalScore.value += levelScore.value
  
  showWin.value = true
  isPlaying.value = false
  saveResult(true)
}

const nextLevel = () => {
  if (currentLevel.value < totalLevels.value) {
    currentLevel.value++
    showWin.value = false
    loadLevel(currentLevel.value)
    isPlaying.value = true
  }
}

const resetLevel = () => {
  loadLevel(currentLevel.value)
}

const saveResult = async (completed) => {
  const timeSpent = gameStartTime.value ? Math.floor((Date.now() - gameStartTime.value) / 1000) : 0

  try {
    await submitGameRecord(6, {  // game_id: 6 (推箱子)
      score: totalScore.value,
      level_reached: currentLevel.value,
      time_spent: timeSpent,
      game_data: {
        level: currentLevel.value,
        moves: moves.value,
        completed
      }
    })
    isPlaying.value = false
  } catch (error) {
    console.error('提交记录失败:', error)
  }
}

const handleKeyDown = (e) => {
  if (!gameStarted.value) return
  
  const keyMap = {
    ArrowUp: 'up',
    ArrowDown: 'down',
    ArrowLeft: 'left',
    ArrowRight: 'right',
    w: 'up',
    s: 'down',
    a: 'left',
    d: 'right'
  }
  
  const direction = keyMap[e.key]
  if (direction) {
    e.preventDefault()
    move(direction)
  } else if (e.key === 'z' && (e.ctrlKey || e.metaKey)) {
    e.preventDefault()
    undoMove()
  }
}

const goBack = async () => {
  if (isPlaying.value) {
    await saveResult(false)
  }
  router.push('/games')
}

onMounted(() => {
  window.addEventListener('keydown', handleKeyDown)
  
  // 加载保存的数据
  const saved = localStorage.getItem('sokoban-best-moves')
  if (saved) {
    bestMoves.value = JSON.parse(saved)
  }
  
  const completed = localStorage.getItem('sokoban-completed')
  if (completed) {
    completedLevels.value = JSON.parse(completed)
  }
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeyDown)
})
</script>

<style lang="scss" scoped>
.sokoban-game {
  min-height: 100vh;
  background: linear-gradient(135deg, #74b9ff 0%, #a29bfe 100%);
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
  max-width: 500px;

  h2 {
    margin: 0 0 10px;
    color: #303133;
  }

  .desc {
    color: #606266;
    margin: 5px 0;
  }

  .level-select {
    margin: 30px 0;

    h3 {
      color: #303133;
      margin-bottom: 15px;
    }

    .level-grid {
      display: grid;
      grid-template-columns: repeat(5, 1fr);
      gap: 10px;

      .level-btn {
        position: relative;
        height: 60px;
        font-size: 20px;
        font-weight: bold;
        border: 2px solid #409eff;
        border-radius: 10px;
        background: white;
        color: #409eff;
        cursor: pointer;
        transition: all 0.2s;

        &:hover {
          background: #409eff;
          color: white;
        }

        &.completed {
          background: #67c23a;
          color: white;
          border-color: #67c23a;

          .check {
            position: absolute;
            top: 2px;
            right: 2px;
            font-size: 12px;
          }
        }
      }
    }
  }

  .start-btn {
    min-width: 160px;
  }
}

.game-container {
  max-width: 600px;
  margin: 0 auto;
}

.game-board {
  background: white;
  border-radius: 15px;
  padding: 20px;
  margin-bottom: 20px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.board-row {
  display: flex;
  justify-content: center;
}

.board-cell {
  width: 50px;
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  border: 1px solid #e0e0e0;
  
  &.wall {
    background: #606266;
  }
  
  &.target {
    background: #e1f3d8;
  }
  
  &.player {
    background: #ecf5ff;
  }
}

.game-controls {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.control-buttons {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 10px;

  .dir-row {
    display: flex;
    gap: 10px;
  }

  .dir-btn {
    width: 60px;
    height: 60px;
    font-size: 28px;
    border: none;
    border-radius: 10px;
    background: white;
    color: #409eff;
    cursor: pointer;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    transition: all 0.2s;

    &:hover {
      background: #409eff;
      color: white;
      transform: translateY(-2px);
    }

    &:active {
      transform: translateY(0);
    }
  }
}

.action-buttons {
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
  }

  .new-record {
    color: #f56c6c;
    font-weight: bold;
    font-size: 20px;
  }

  .win-score {
    font-size: 24px;
    font-weight: bold;
    color: #67c23a;
    margin-top: 15px;
  }
}
</style>
