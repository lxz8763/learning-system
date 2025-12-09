<template>
  <div class="game-2048">
    <div class="game-header">
      <el-button @click="goBack" text><el-icon><ArrowLeft /></el-icon> 返回</el-button>
      <h1>🎲 2048</h1>
      <div class="game-info">
        <span class="score">得分: {{ score }}</span>
        <span class="best">最高: {{ bestScore }}</span>
        <el-button @click="restartGame" type="primary" size="small">重新开始</el-button>
      </div>
    </div>

    <div class="game-container">
      <div class="game-board">
        <div class="grid-container">
          <div v-for="i in 16" :key="'bg-' + i" class="grid-cell"></div>
        </div>
        <div class="tile-container">
          <transition-group name="tile">
            <div 
              v-for="tile in tiles" 
              :key="tile.id"
              class="tile"
              :class="`tile-${tile.value} tile-position-${tile.row}-${tile.col}`"
            >
              {{ tile.value }}
            </div>
          </transition-group>
        </div>
      </div>

      <div class="game-message" v-if="gameOver || gameWon">
        <div class="message-content">
          <p v-if="gameWon" class="win-text">🎉 你赢了！</p>
          <p v-else class="lose-text">😢 游戏结束！无法继续移动了</p>
          <p class="final-score">最终得分: {{ score }}</p>
          <p v-if="!gameWon" class="max-tile">最大方块: {{ maxTileValue }}</p>
          <el-button type="primary" @click="restartGame">再来一次</el-button>
        </div>
      </div>
    </div>

    <div class="instructions">
      <p>使用方向键 ← ↑ → ↓ 移动方块</p>
      <p>合并相同数字的方块，达到 2048 即可获胜！</p>
    </div>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { submitGameRecord } from '@/api/games'

const router = useRouter()
const score = ref(0)
const bestScore = ref(parseInt(localStorage.getItem('2048-best-score') || '0'))
const tiles = ref([])
const gameOver = ref(false)
const gameWon = ref(false)
const grid = ref(Array(4).fill().map(() => Array(4).fill(null)))
const gameStartTime = ref(null)
const isPlaying = ref(false)
let nextId = 0

const maxTileValue = computed(() => {
  if (tiles.value.length === 0) return 0
  return Math.max(...tiles.value.map(t => t.value))
})

const initGame = () => {
  score.value = 0
  gameOver.value = false
  gameWon.value = false
  tiles.value = []
  grid.value = Array(4).fill().map(() => Array(4).fill(null))
  nextId = 0
  gameStartTime.value = Date.now()
  isPlaying.value = true
  
  addRandomTile()
  addRandomTile()
}

const addRandomTile = () => {
  const emptyCells = []
  for (let row = 0; row < 4; row++) {
    for (let col = 0; col < 4; col++) {
      if (!grid.value[row][col]) {
        emptyCells.push({ row, col })
      }
    }
  }

  if (emptyCells.length === 0) return false

  const { row, col } = emptyCells[Math.floor(Math.random() * emptyCells.length)]
  const value = Math.random() < 0.9 ? 2 : 4
  
  const tile = { id: nextId++, row, col, value }
  tiles.value.push(tile)
  grid.value[row][col] = tile
  
  return true
}

const move = (direction) => {
  if (gameOver.value || gameWon.value) return

  let moved = false
  const vectors = {
    up: { x: 0, y: -1 },
    down: { x: 0, y: 1 },
    left: { x: -1, y: 0 },
    right: { x: 1, y: 0 }
  }

  const vector = vectors[direction]
  const traversals = buildTraversals(vector)
  
  // 清空合并标记
  tiles.value.forEach(tile => tile.merged = false)

  traversals.x.forEach(x => {
    traversals.y.forEach(y => {
      const tile = grid.value[y][x]
      if (tile) {
        const positions = findFarthestPosition({ x, y }, vector)
        const next = grid.value[positions.next.y]?.[positions.next.x]

        if (next && next.value === tile.value && !next.merged) {
          // 合并
          const merged = { 
            id: nextId++, 
            row: positions.next.y, 
            col: positions.next.x, 
            value: tile.value * 2,
            merged: true
          }
          
          grid.value[y][x] = null
          grid.value[positions.next.y][positions.next.x] = merged
          
          tiles.value = tiles.value.filter(t => t.id !== tile.id && t.id !== next.id)
          tiles.value.push(merged)
          
          score.value += merged.value
          moved = true

          if (merged.value === 2048) {
            gameWon.value = true
            saveResult()
          }
        } else {
          // 移动
          if (positions.farthest.x !== x || positions.farthest.y !== y) {
            grid.value[y][x] = null
            grid.value[positions.farthest.y][positions.farthest.x] = tile
            tile.row = positions.farthest.y
            tile.col = positions.farthest.x
            moved = true
          }
        }
      }
    })
  })

  if (moved) {
    setTimeout(() => {
      const added = addRandomTile()
      // 检查游戏是否结束：没有空格且无法移动
      if (!movesAvailable()) {
        setTimeout(() => {
          gameOver.value = true
          saveResult()
        }, 200)
      }
    }, 150)
  } else {
    // 即使没有移动，也检查是否还有可用移动
    if (!movesAvailable()) {
      setTimeout(() => {
        gameOver.value = true
        saveResult()
      }, 200)
    }
  }
}

const buildTraversals = (vector) => {
  const traversals = { x: [], y: [] }

  for (let pos = 0; pos < 4; pos++) {
    traversals.x.push(pos)
    traversals.y.push(pos)
  }

  if (vector.x === 1) traversals.x = traversals.x.reverse()
  if (vector.y === 1) traversals.y = traversals.y.reverse()

  return traversals
}

const findFarthestPosition = (cell, vector) => {
  let previous
  do {
    previous = cell
    cell = { x: previous.x + vector.x, y: previous.y + vector.y }
  } while (withinBounds(cell) && !grid.value[cell.y][cell.x])

  return {
    farthest: previous,
    next: cell
  }
}

const withinBounds = (position) => {
  return position.x >= 0 && position.x < 4 && position.y >= 0 && position.y < 4
}

const movesAvailable = () => {
  for (let row = 0; row < 4; row++) {
    for (let col = 0; col < 4; col++) {
      const tile = grid.value[row][col]
      if (!tile) return true
      
      // 检查相邻格子
      const directions = [{ x: 0, y: -1 }, { x: 1, y: 0 }, { x: 0, y: 1 }, { x: -1, y: 0 }]
      for (const dir of directions) {
        const nextRow = row + dir.y
        const nextCol = col + dir.x
        if (withinBounds({ x: nextCol, y: nextRow })) {
          const nextTile = grid.value[nextRow][nextCol]
          if (nextTile && nextTile.value === tile.value) {
            return true
          }
        }
      }
    }
  }
  return false
}

const handleKeyDown = (e) => {
  const keyMap = {
    ArrowUp: 'up',
    ArrowDown: 'down',
    ArrowLeft: 'left',
    ArrowRight: 'right'
  }

  const direction = keyMap[e.key]
  if (direction) {
    e.preventDefault()
    move(direction)
  }
}

const restartGame = async () => {
  // 如果有正在进行的游戏且有分数，先保存
  if (isPlaying.value && score.value > 0) {
    await saveResult()
  }
  initGame()
}

const saveResult = async () => {
  // 如果没有正在进行的游戏或分数为0，不保存
  if (!isPlaying.value || score.value === 0) return
  
  if (score.value > bestScore.value) {
    bestScore.value = score.value
    localStorage.setItem('2048-best-score', score.value.toString())
  }

  // 计算游戏时长（秒）
  const timeSpent = gameStartTime.value ? Math.floor((Date.now() - gameStartTime.value) / 1000) : 0
  
  try {
    await submitGameRecord(5, {  // game_id: 5 (2048)
      score: score.value,
      level_reached: gameWon.value ? 2048 : Math.max(...tiles.value.map(t => t.value)),
      time_spent: timeSpent,
      game_data: {
        won: gameWon.value,
        max_tile: Math.max(...tiles.value.map(t => t.value)),
        final_state: gameOver.value ? 'lost' : (gameWon.value ? 'won' : 'quit')
      }
    })
    isPlaying.value = false  // 标记游戏已结束
  } catch (error) {
    console.error('提交记录失败:', error)
  }
}

const goBack = async () => {
  // 如果有正在进行的游戏且有分数，先保存
  if (isPlaying.value && score.value > 0) {
    await saveResult()
  }
  router.push('/games')
}

onMounted(() => {
  initGame()
  window.addEventListener('keydown', handleKeyDown)
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeyDown)
})
</script>

<style lang="scss" scoped>
.game-2048 {
  min-height: 100vh;
  background: linear-gradient(135deg, #fad0c4 0%, #ffd1ff 100%);
  padding: 20px;
}

.game-header {
  text-align: center;
  color: #776e65;
  margin-bottom: 30px;

  h1 {
    font-size: 48px;
    margin: 10px 0;
    font-weight: bold;
  }

  .game-info {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 20px;
    font-size: 20px;
    margin-top: 15px;

    .score, .best {
      background: #bbada0;
      color: white;
      padding: 10px 20px;
      border-radius: 8px;
      font-weight: bold;
    }

    .best {
      background: #edc22e;
    }
  }
}

.game-container {
  max-width: 500px;
  margin: 0 auto;
  position: relative;
}

.game-board {
  background: #bbada0;
  border-radius: 10px;
  padding: 15px;
  position: relative;
  width: 100%;
  aspect-ratio: 1;
}

.grid-container {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  grid-template-rows: repeat(4, 1fr);
  gap: 15px;
  height: 100%;
}

.grid-cell {
  background: rgba(238, 228, 218, 0.35);
  border-radius: 6px;
}

.tile-container {
  position: absolute;
  top: 15px;
  left: 15px;
  right: 15px;
  bottom: 15px;
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  grid-template-rows: repeat(4, 1fr);
  gap: 15px;
  pointer-events: none;
}

.tile {
  position: absolute;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 32px;
  font-weight: bold;
  border-radius: 6px;
  transition: all 0.15s ease-in-out;
}

// 位置类 - 使用grid的方式精确对齐
@for $row from 0 through 3 {
  @for $col from 0 through 3 {
    .tile-position-#{$row}-#{$col} {
      top: calc((100% + 15px) / 4 * #{$row});
      left: calc((100% + 15px) / 4 * #{$col});
      width: calc((100% + 15px) / 4 - 15px);
      height: calc((100% + 15px) / 4 - 15px);
    }
  }
}

// 数字颜色
.tile-2 { background: #eee4da; color: #776e65; }
.tile-4 { background: #ede0c8; color: #776e65; }
.tile-8 { background: #f2b179; color: #f9f6f2; }
.tile-16 { background: #f59563; color: #f9f6f2; }
.tile-32 { background: #f67c5f; color: #f9f6f2; }
.tile-64 { background: #f65e3b; color: #f9f6f2; }
.tile-128 { background: #edcf72; color: #f9f6f2; font-size: 28px; }
.tile-256 { background: #edcc61; color: #f9f6f2; font-size: 28px; }
.tile-512 { background: #edc850; color: #f9f6f2; font-size: 28px; }
.tile-1024 { background: #edc53f; color: #f9f6f2; font-size: 24px; }
.tile-2048 { background: #edc22e; color: #f9f6f2; font-size: 24px; }
.tile-4096 { background: #3c3a32; color: #f9f6f2; font-size: 20px; }

.tile-enter-active {
  animation: appear 0.2s ease;
}

@keyframes appear {
  from {
    transform: scale(0);
    opacity: 0;
  }
  to {
    transform: scale(1);
    opacity: 1;
  }
}

.game-message {
  position: absolute;
  top: 0;
  right: 0;
  bottom: 0;
  left: 0;
  background: rgba(238, 228, 218, 0.95);
  border-radius: 10px;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 100;

  .message-content {
    text-align: center;

    p {
      font-size: 36px;
      font-weight: bold;
      color: #776e65;
      margin: 10px 0;
    }

    .win-text {
      color: #edc22e;
      animation: bounce 0.5s ease;
    }

    .lose-text {
      color: #f67c5f;
      font-size: 32px;
    }

    .final-score {
      font-size: 24px;
      margin-bottom: 20px;
    }

    .max-tile {
      font-size: 20px;
      color: #8f7a66;
      margin-top: -10px;
      margin-bottom: 15px;
    }
  }
}

@keyframes bounce {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.1); }
}

.instructions {
  max-width: 500px;
  margin: 20px auto;
  text-align: center;
  color: #776e65;
  font-size: 14px;

  p {
    margin: 5px 0;
  }
}
</style>
