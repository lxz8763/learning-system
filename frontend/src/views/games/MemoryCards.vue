<template>
  <div class="memory-cards-game">
    <div class="game-header">
      <el-button @click="goBack" text><el-icon><ArrowLeft /></el-icon> 返回</el-button>
      <h1>🃏 卡片记忆配对</h1>
      <div class="game-info">
        <span class="timer">⏱️ {{ formatTime(elapsedTime) }}</span>
        <span class="moves">🎯 移动: {{ moves }}</span>
        <span class="score">⭐ 分数: {{ score }}</span>
      </div>
    </div>

    <!-- 游戏状态 -->
    <div class="game-status" v-if="!gameStarted">
      <div class="start-panel">
        <h2>选择难度</h2>
        <div class="difficulty-options">
          <el-radio-group v-model="difficulty" size="large">
            <el-radio-button value="easy">简单 (4x3)</el-radio-button>
            <el-radio-button value="medium">中等 (4x4)</el-radio-button>
            <el-radio-button value="hard">困难 (6x4)</el-radio-button>
          </el-radio-group>
        </div>
        <el-button type="primary" size="large" @click="startGame" class="start-btn">
          开始游戏
        </el-button>
      </div>
    </div>

    <!-- 游戏面板 -->
    <div v-else class="game-board" :class="`difficulty-${difficulty}`">
      <div 
        v-for="(card, index) in cards" 
        :key="index"
        class="card"
        :class="{ flipped: card.flipped, matched: card.matched }"
        @click="flipCard(index)"
      >
        <div class="card-inner">
          <div class="card-front">?</div>
          <div class="card-back">{{ card.emoji }}</div>
        </div>
      </div>
    </div>

    <!-- 游戏结束对话框 -->
    <el-dialog v-model="showResult" title="游戏完成！" width="400px" :close-on-click-modal="false">
      <div class="result-panel">
        <div class="result-icon">🎉</div>
        <div class="result-stats">
          <p><strong>用时:</strong> {{ formatTime(elapsedTime) }}</p>
          <p><strong>移动:</strong> {{ moves }} 次</p>
          <p><strong>得分:</strong> {{ score }} 分</p>
        </div>
      </div>
      <template #footer>
        <el-button @click="showResult = false; startGame()">再玩一次</el-button>
        <el-button type="primary" @click="goBack">返回大厅</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { submitGameRecord } from '@/api/games'

const router = useRouter()

const difficulty = ref('medium')
const gameStarted = ref(false)
const cards = ref([])
const flippedCards = ref([])
const moves = ref(0)
const score = ref(0)
const elapsedTime = ref(0)
const timer = ref(null)
const showResult = ref(false)
const isPlaying = ref(false)  // 标记游戏是否正在进行

// 卡片图案库
const emojis = [
  '🐶', '🐱', '🐭', '🐹', '🐰', '🦊', '🐻', '🐼',
  '🐨', '🐯', '🦁', '🐮', '🐷', '🐸', '🐵', '🐔',
  '🦆', '🦅', '🦉', '🐺', '🐗', '🐴', '🦄', '🐝'
]

const gridConfig = {
  easy: { rows: 3, cols: 4 },
  medium: { rows: 4, cols: 4 },
  hard: { rows: 4, cols: 6 }
}

const startGame = () => {
  const config = gridConfig[difficulty.value]
  const totalCards = config.rows * config.cols
  const pairsCount = totalCards / 2

  // 随机选择图案
  const selectedEmojis = [...emojis].sort(() => Math.random() - 0.5).slice(0, pairsCount)
  const gameEmojis = [...selectedEmojis, ...selectedEmojis].sort(() => Math.random() - 0.5)

  cards.value = gameEmojis.map(emoji => ({
    emoji,
    flipped: false,
    matched: false
  }))

  gameStarted.value = true
  isPlaying.value = true
  moves.value = 0
  score.value = 1000
  elapsedTime.value = 0
  flippedCards.value = []
  showResult.value = false

  // 启动计时器
  if (timer.value) clearInterval(timer.value)
  timer.value = setInterval(() => {
    elapsedTime.value++
  }, 1000)
}

const flipCard = (index) => {
  const card = cards.value[index]
  
  // 已翻开或已匹配的卡片不能再翻
  if (card.flipped || card.matched || flippedCards.value.length >= 2) {
    return
  }

  card.flipped = true
  flippedCards.value.push(index)

  if (flippedCards.value.length === 2) {
    moves.value++
    checkMatch()
  }
}

const checkMatch = () => {
  const [index1, index2] = flippedCards.value
  const card1 = cards.value[index1]
  const card2 = cards.value[index2]

  if (card1.emoji === card2.emoji) {
    // 匹配成功
    setTimeout(() => {
      card1.matched = true
      card2.matched = true
      flippedCards.value = []
      
      // 检查是否游戏结束
      if (cards.value.every(c => c.matched)) {
        gameOver()
      }
    }, 600)
  } else {
    // 不匹配，翻回去
    setTimeout(() => {
      card1.flipped = false
      card2.flipped = false
      flippedCards.value = []
      score.value = Math.max(0, score.value - 10) // 扣分
    }, 1000)
  }
}

const gameOver = () => {
  if (timer.value) {
    clearInterval(timer.value)
    timer.value = null
  }

  // 计算最终得分
  const timePenalty = Math.floor(elapsedTime.value / 10) * 5
  const movePenalty = Math.max(0, (moves.value - cards.value.length / 2) * 5)
  score.value = Math.max(100, score.value - timePenalty - movePenalty)

  showResult.value = true
  isPlaying.value = false

  // 提交记录
  submitRecord()
}

const submitRecord = async () => {
  // 如果没有开始游戏或分数为0，不保存
  if (!isPlaying.value && score.value === 0) return
  
  try {
    await submitGameRecord(1, {  // game_id: 1 (卡片记忆)
      score: score.value,
      level_reached: difficulty.value === 'easy' ? 1 : difficulty.value === 'medium' ? 2 : 3,
      time_spent: elapsedTime.value,
      game_data: {
        difficulty: difficulty.value,
        moves: moves.value,
        completed: !isPlaying.value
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
  // 如果游戏正在进行且有移动，先保存
  if (isPlaying.value && moves.value > 0) {
    if (timer.value) {
      clearInterval(timer.value)
    }
    await submitRecord()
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
.memory-cards-game {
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
    margin: 0 0 20px;
    color: #303133;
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
  display: grid;
  gap: 12px;
  max-width: 800px;
  margin: 0 auto;
  padding: 20px;

  &.difficulty-easy {
    grid-template-columns: repeat(4, 1fr);
    grid-template-rows: repeat(3, 120px);
  }

  &.difficulty-medium {
    grid-template-columns: repeat(4, 1fr);
    grid-template-rows: repeat(4, 120px);
  }

  &.difficulty-hard {
    grid-template-columns: repeat(6, 1fr);
    grid-template-rows: repeat(4, 100px);
  }
}

.card {
  perspective: 1000px;
  cursor: pointer;

  .card-inner {
    position: relative;
    width: 100%;
    height: 100%;
    transition: transform 0.6s;
    transform-style: preserve-3d;
  }

  &.flipped .card-inner,
  &.matched .card-inner {
    transform: rotateY(180deg);
  }

  .card-front,
  .card-back {
    position: absolute;
    width: 100%;
    height: 100%;
    backface-visibility: hidden;
    display: flex;
    align-items: center;
    justify-content: center;
    border-radius: 12px;
    font-size: 48px;
    font-weight: bold;
    box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
  }

  .card-front {
    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
    color: white;
  }

  .card-back {
    background: white;
    transform: rotateY(180deg);
  }

  &.matched {
    .card-back {
      background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
      animation: pulse 0.5s ease;
    }
  }
}

@keyframes pulse {
  0%, 100% { transform: rotateY(180deg) scale(1); }
  50% { transform: rotateY(180deg) scale(1.1); }
}

.result-panel {
  text-align: center;

  .result-icon {
    font-size: 80px;
    margin-bottom: 20px;
  }

  .result-stats {
    font-size: 16px;
    line-height: 2;

    strong {
      color: #303133;
    }
  }
}
</style>
