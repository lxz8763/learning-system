<template>
  <div class="number-sequence-game">
    <div class="game-header">
      <el-button @click="goBack" text><el-icon><ArrowLeft /></el-icon> 返回</el-button>
      <h1>🔢 数字序列记忆</h1>
      <div class="game-info">
        <span class="level">关卡: {{ level }}</span>
        <span class="score">得分: {{ score }}</span>
        <span class="best">最佳: {{ bestLevel }}</span>
      </div>
    </div>

    <!-- 开始界面 -->
    <div class="game-status" v-if="!gameStarted">
      <div class="start-panel">
        <h2>数字序列记忆挑战</h2>
        <p class="desc">记住数字序列，然后按顺序输入</p>
        <p class="desc">序列长度会逐渐增加！</p>
        <div class="difficulty-options">
          <el-radio-group v-model="difficulty" size="large">
            <el-radio-button value="easy">简单 (3位起)</el-radio-button>
            <el-radio-button value="medium">中等 (4位起)</el-radio-button>
            <el-radio-button value="hard">困难 (5位起)</el-radio-button>
          </el-radio-group>
        </div>
        <el-button type="primary" size="large" @click="startGame" class="start-btn">
          开始挑战
        </el-button>
      </div>
    </div>

    <!-- 游戏界面 -->
    <div v-else class="game-container">
      <!-- 显示序列阶段 -->
      <div v-if="phase === 'show'" class="sequence-display">
        <h3>记住这个数字序列</h3>
        <div class="countdown">{{ countdown }}</div>
        <div class="number-sequence">
          <div v-for="(num, index) in currentSequence" :key="index" 
               class="number-item"
               :class="{ active: index === showIndex }">
            {{ showIndex >= index ? num : '?' }}
          </div>
        </div>
        <div class="progress-bar">
          <div class="progress" :style="{ width: (showIndex + 1) / currentSequence.length * 100 + '%' }"></div>
        </div>
      </div>

      <!-- 输入阶段 -->
      <div v-else-if="phase === 'input'" class="input-phase">
        <h3>请输入刚才的数字序列</h3>
        <div class="number-display">
          <div v-for="(num, index) in userInput" :key="index" class="input-number">
            {{ num }}
          </div>
          <div class="cursor blink">|</div>
        </div>
        <div class="number-pad">
          <button v-for="n in 10" :key="n-1" 
                  @click="inputNumber(n-1)" 
                  class="num-btn">
            {{ n-1 }}
          </button>
          <button @click="deleteNumber" class="num-btn delete">删除</button>
          <button @click="submitAnswer" class="num-btn submit" :disabled="userInput.length !== currentSequence.length">
            提交
          </button>
        </div>
      </div>

      <!-- 结果阶段 -->
      <div v-else-if="phase === 'result'" class="result-phase">
        <div class="result-icon">{{ isCorrect ? '🎉' : '😢' }}</div>
        <h3>{{ isCorrect ? '回答正确！' : '回答错误' }}</h3>
        <div class="comparison">
          <div class="seq-row">
            <span class="label">正确答案:</span>
            <span class="sequence">{{ currentSequence.join(' ') }}</span>
          </div>
          <div class="seq-row">
            <span class="label">你的答案:</span>
            <span class="sequence" :class="{ wrong: !isCorrect }">{{ userInput.join(' ') }}</span>
          </div>
        </div>
        <div class="result-actions">
          <el-button v-if="isCorrect" type="primary" @click="nextLevel">下一关</el-button>
          <el-button v-else @click="restartGame">重新开始</el-button>
          <el-button @click="goBack">返回大厅</el-button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { submitGameRecord } from '@/api/games'

const router = useRouter()
const difficulty = ref('medium')
const gameStarted = ref(false)
const level = ref(1)
const score = ref(0)
const bestLevel = ref(parseInt(localStorage.getItem('number-sequence-best') || '1'))
const phase = ref('show') // show, input, result
const currentSequence = ref([])
const userInput = ref([])
const showIndex = ref(-1)
const countdown = ref(3)
const isCorrect = ref(false)
const isPlaying = ref(false)
const gameStartTime = ref(null)

const difficultyConfig = {
  easy: { start: 3, increment: 1 },
  medium: { start: 4, increment: 1 },
  hard: { start: 5, increment: 1 }
}

const startGame = () => {
  gameStarted.value = true
  isPlaying.value = true
  gameStartTime.value = Date.now()
  level.value = 1
  score.value = 0
  showSequence()
}

const generateSequence = () => {
  const config = difficultyConfig[difficulty.value]
  const length = config.start + (level.value - 1) * config.increment
  const sequence = []
  for (let i = 0; i < length; i++) {
    sequence.push(Math.floor(Math.random() * 10))
  }
  return sequence
}

const showSequence = () => {
  phase.value = 'show'
  currentSequence.value = generateSequence()
  userInput.value = []
  showIndex.value = -1
  countdown.value = 3

  // 倒计时
  const countdownTimer = setInterval(() => {
    countdown.value--
    if (countdown.value === 0) {
      clearInterval(countdownTimer)
      startShowingNumbers()
    }
  }, 1000)
}

const startShowingNumbers = () => {
  showIndex.value = 0
  const showTimer = setInterval(() => {
    showIndex.value++
    if (showIndex.value >= currentSequence.value.length) {
      clearInterval(showTimer)
      setTimeout(() => {
        phase.value = 'input'
      }, 500)
    }
  }, 800)
}

const inputNumber = (num) => {
  if (userInput.value.length < currentSequence.value.length) {
    userInput.value.push(num)
  }
}

const deleteNumber = () => {
  userInput.value.pop()
}

const submitAnswer = () => {
  if (userInput.value.length !== currentSequence.value.length) return

  isCorrect.value = userInput.value.every((num, index) => num === currentSequence.value[index])
  
  if (isCorrect.value) {
    score.value += level.value * 100
    if (level.value > bestLevel.value) {
      bestLevel.value = level.value
      localStorage.setItem('number-sequence-best', level.value.toString())
    }
  } else {
    // 游戏结束
    isPlaying.value = false
    saveResult()
  }

  phase.value = 'result'
}

const nextLevel = () => {
  level.value++
  showSequence()
}

const restartGame = () => {
  startGame()
}

const saveResult = async () => {
  if (score.value === 0) return

  const timeSpent = gameStartTime.value ? Math.floor((Date.now() - gameStartTime.value) / 1000) : 0

  try {
    await submitGameRecord(2, {  // game_id: 2 (数字序列)
      score: score.value,
      level_reached: level.value,
      time_spent: timeSpent,
      game_data: {
        difficulty: difficulty.value,
        max_level: level.value,
        sequence_length: currentSequence.value.length
      }
    })
    isPlaying.value = false
  } catch (error) {
    console.error('提交记录失败:', error)
  }
}

const goBack = async () => {
  if (isPlaying.value && score.value > 0) {
    await saveResult()
  }
  router.push('/games')
}
</script>

<style lang="scss" scoped>
.number-sequence-game {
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
  max-width: 500px;

  h2 {
    margin: 0 0 10px;
    color: #303133;
  }

  .desc {
    color: #606266;
    margin: 5px 0;
  }

  .difficulty-options {
    display: flex;
    justify-content: center;
    margin: 24px 0;
  }

  .start-btn {
    min-width: 160px;
  }
}

.game-container {
  max-width: 800px;
  margin: 0 auto;
}

.sequence-display {
  background: white;
  border-radius: 20px;
  padding: 40px;
  text-align: center;

  h3 {
    color: #303133;
    margin-bottom: 20px;
  }

  .countdown {
    font-size: 72px;
    font-weight: bold;
    color: #667eea;
    margin: 30px 0;
    animation: pulse 1s infinite;
  }

  .number-sequence {
    display: flex;
    justify-content: center;
    gap: 15px;
    margin: 30px 0;
    flex-wrap: wrap;

    .number-item {
      width: 60px;
      height: 60px;
      display: flex;
      align-items: center;
      justify-content: center;
      background: #f5f5f5;
      border-radius: 10px;
      font-size: 32px;
      font-weight: bold;
      color: #999;
      transition: all 0.3s;

      &.active {
        background: #667eea;
        color: white;
        transform: scale(1.2);
      }
    }
  }

  .progress-bar {
    width: 100%;
    height: 8px;
    background: #f5f5f5;
    border-radius: 4px;
    overflow: hidden;
    margin-top: 20px;

    .progress {
      height: 100%;
      background: #667eea;
      transition: width 0.3s;
    }
  }
}

.input-phase {
  background: white;
  border-radius: 20px;
  padding: 40px;
  text-align: center;

  h3 {
    color: #303133;
    margin-bottom: 30px;
  }

  .number-display {
    display: flex;
    justify-content: center;
    align-items: center;
    gap: 10px;
    min-height: 80px;
    margin-bottom: 30px;

    .input-number {
      width: 50px;
      height: 50px;
      display: flex;
      align-items: center;
      justify-content: center;
      background: #667eea;
      color: white;
      border-radius: 10px;
      font-size: 28px;
      font-weight: bold;
    }

    .cursor {
      font-size: 40px;
      color: #667eea;
      font-weight: bold;

      &.blink {
        animation: blink 1s infinite;
      }
    }
  }

  .number-pad {
    display: grid;
    grid-template-columns: repeat(5, 1fr);
    gap: 10px;
    max-width: 400px;
    margin: 0 auto;

    .num-btn {
      height: 60px;
      font-size: 24px;
      font-weight: bold;
      border: none;
      border-radius: 10px;
      background: #667eea;
      color: white;
      cursor: pointer;
      transition: all 0.2s;

      &:hover {
        background: #5568d3;
        transform: translateY(-2px);
      }

      &:active {
        transform: translateY(0);
      }

      &.delete {
        background: #f56c6c;
        grid-column: span 2;
      }

      &.submit {
        background: #67c23a;
        grid-column: span 3;

        &:disabled {
          background: #ccc;
          cursor: not-allowed;
        }
      }
    }
  }
}

.result-phase {
  background: white;
  border-radius: 20px;
  padding: 40px;
  text-align: center;

  .result-icon {
    font-size: 80px;
    margin-bottom: 20px;
  }

  h3 {
    color: #303133;
    margin-bottom: 30px;
  }

  .comparison {
    margin: 30px 0;

    .seq-row {
      display: flex;
      justify-content: center;
      align-items: center;
      gap: 15px;
      margin: 15px 0;

      .label {
        font-weight: bold;
        color: #606266;
        min-width: 100px;
        text-align: right;
      }

      .sequence {
        font-size: 24px;
        font-weight: bold;
        color: #67c23a;
        letter-spacing: 8px;

        &.wrong {
          color: #f56c6c;
        }
      }
    }
  }

  .result-actions {
    display: flex;
    justify-content: center;
    gap: 15px;
    margin-top: 30px;
  }
}

@keyframes pulse {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.1); }
}

@keyframes blink {
  0%, 100% { opacity: 1; }
  50% { opacity: 0; }
}
</style>
