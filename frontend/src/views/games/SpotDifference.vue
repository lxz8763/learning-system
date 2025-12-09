<template>
  <div class="spot-difference-game">
    <div class="game-header">
      <el-button @click="goBack" text><el-icon><ArrowLeft /></el-icon> 返回</el-button>
      <h1>🔍 找不同</h1>
      <div class="game-info">
        <span class="timer">⏱️ {{ formatTime(elapsedTime) }}</span>
        <span class="found">✓ 已找到: {{ foundDifferences.length }}/{{ totalDifferences }}</span>
        <span class="level">关卡: {{ level }}</span>
      </div>
    </div>

    <!-- 开始界面 -->
    <div class="game-status" v-if="!gameStarted">
      <div class="start-panel">
        <h2>找不同挑战</h2>
        <p class="desc">在两张图片中找出所有不同之处</p>
        <p class="desc">点击不同的地方即可标记</p>
        <div class="difficulty-options">
          <el-radio-group v-model="difficulty" size="large">
            <el-radio-button value="easy">简单 (3处不同)</el-radio-button>
            <el-radio-button value="medium">中等 (5处不同)</el-radio-button>
            <el-radio-button value="hard">困难 (7处不同)</el-radio-button>
          </el-radio-group>
        </div>
        <el-button type="primary" size="large" @click="startGame" class="start-btn">
          开始游戏
        </el-button>
      </div>
    </div>

    <!-- 游戏界面 -->
    <div v-else class="game-container">
      <div class="images-container">
        <div class="image-panel" v-for="(img, panelIndex) in 2" :key="panelIndex">
          <h3>{{ panelIndex === 0 ? '原图' : '找不同' }}</h3>
          <div class="canvas-container">
            <canvas 
              :ref="el => canvasRefs[panelIndex] = el"
              @click="handleCanvasClick($event, panelIndex)"
              class="game-canvas"
            ></canvas>
            <!-- 标记圆圈 -->
            <div v-for="(diff, index) in foundDifferences" :key="index"
                 class="marker"
                 :style="{ 
                   left: diff.x + 'px', 
                   top: diff.y + 'px',
                   opacity: panelIndex === 0 ? 1 : 0
                 }">
            </div>
          </div>
        </div>
      </div>

      <div class="game-controls">
        <el-button @click="showHint" :disabled="hintUsed >= maxHints">
          💡 提示 ({{ maxHints - hintUsed }})
        </el-button>
        <el-button @click="restartGame">重新开始</el-button>
      </div>
    </div>

    <!-- 完成对话框 -->
    <el-dialog v-model="showWin" title="恭喜完成！" width="400px">
      <div class="win-content">
        <div class="win-icon">🎉</div>
        <p class="win-time">用时: {{ formatTime(elapsedTime) }}</p>
        <p class="win-hints">使用提示: {{ hintUsed }} 次</p>
        <p class="win-score">得分: {{ score }}</p>
      </div>
      <template #footer>
        <el-button @click="nextLevel">下一关</el-button>
        <el-button type="primary" @click="goBack">返回大厅</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { ArrowLeft } from '@element-plus/icons-vue'
import { submitGameRecord } from '@/api/games'

const router = useRouter()
const difficulty = ref('medium')
const gameStarted = ref(false)
const level = ref(1)
const elapsedTime = ref(0)
const timer = ref(null)
const foundDifferences = ref([])
const totalDifferences = ref(5)
const differences = ref([])
const canvasRefs = ref([])
const showWin = ref(false)
const score = ref(0)
const hintUsed = ref(0)
const maxHints = ref(3)
const isPlaying = ref(false)
const gameStartTime = ref(null)

const difficultyConfig = {
  easy: 3,
  medium: 5,
  hard: 7
}

const startGame = async () => {
  gameStarted.value = true
  isPlaying.value = true
  gameStartTime.value = Date.now()
  level.value = 1
  score.value = 0
  elapsedTime.value = 0
  hintUsed.value = 0
  
  await nextTick()
  initCanvas()
  
  if (timer.value) clearInterval(timer.value)
  timer.value = setInterval(() => {
    elapsedTime.value++
  }, 1000)
}

const initCanvas = () => {
  totalDifferences.value = difficultyConfig[difficulty.value]
  foundDifferences.value = []
  differences.value = generateDifferences()
  
  canvasRefs.value.forEach((canvas, index) => {
    if (canvas) {
      const ctx = canvas.getContext('2d')
      canvas.width = 400
      canvas.height = 300
      drawImage(ctx, index)
    }
  })
}

const generateDifferences = () => {
  const diffs = []
  const count = totalDifferences.value
  
  for (let i = 0; i < count; i++) {
    diffs.push({
      x: 50 + Math.random() * 300,
      y: 50 + Math.random() * 200,
      size: 20 + Math.random() * 30,
      type: ['circle', 'rect', 'color'][Math.floor(Math.random() * 3)]
    })
  }
  
  return diffs
}

const drawImage = (ctx, panelIndex) => {
  // 绘制背景
  const gradient = ctx.createLinearGradient(0, 0, 400, 300)
  gradient.addColorStop(0, '#f0f9ff')
  gradient.addColorStop(1, '#e0f2fe')
  ctx.fillStyle = gradient
  ctx.fillRect(0, 0, 400, 300)
  
  // 绘制一些基础图形
  drawBaseShapes(ctx)
  
  // 在右图中添加不同之处
  if (panelIndex === 1) {
    differences.value.forEach(diff => {
      drawDifference(ctx, diff)
    })
  }
}

const drawBaseShapes = (ctx) => {
  // 绘制一些装饰图形
  const shapes = [
    { type: 'circle', x: 100, y: 100, r: 40, color: '#fbbf24' },
    { type: 'rect', x: 250, y: 80, w: 60, h: 60, color: '#60a5fa' },
    { type: 'circle', x: 320, y: 200, r: 35, color: '#34d399' },
    { type: 'rect', x: 80, y: 200, w: 50, h: 50, color: '#f87171' },
    { type: 'triangle', x: 180, y: 220, size: 40, color: '#a78bfa' }
  ]
  
  shapes.forEach(shape => {
    if (shape.type === 'circle') {
      ctx.fillStyle = shape.color
      ctx.beginPath()
      ctx.arc(shape.x, shape.y, shape.r, 0, Math.PI * 2)
      ctx.fill()
    } else if (shape.type === 'rect') {
      ctx.fillStyle = shape.color
      ctx.fillRect(shape.x, shape.y, shape.w, shape.h)
    } else if (shape.type === 'triangle') {
      ctx.fillStyle = shape.color
      ctx.beginPath()
      ctx.moveTo(shape.x, shape.y - shape.size / 2)
      ctx.lineTo(shape.x - shape.size / 2, shape.y + shape.size / 2)
      ctx.lineTo(shape.x + shape.size / 2, shape.y + shape.size / 2)
      ctx.closePath()
      ctx.fill()
    }
  })
}

const drawDifference = (ctx, diff) => {
  if (diff.type === 'circle') {
    ctx.fillStyle = '#ec4899'
    ctx.beginPath()
    ctx.arc(diff.x, diff.y, diff.size / 2, 0, Math.PI * 2)
    ctx.fill()
  } else if (diff.type === 'rect') {
    ctx.fillStyle = '#8b5cf6'
    ctx.fillRect(diff.x - diff.size / 2, diff.y - diff.size / 2, diff.size, diff.size)
  } else if (diff.type === 'color') {
    ctx.fillStyle = '#10b981'
    ctx.fillRect(diff.x - 15, diff.y - 15, 30, 30)
  }
}

const handleCanvasClick = (event, panelIndex) => {
  const canvas = canvasRefs.value[panelIndex]
  const rect = canvas.getBoundingClientRect()
  const x = event.clientX - rect.left
  const y = event.clientY - rect.top
  
  // 检查是否点击了某个不同之处
  for (let i = 0; i < differences.value.length; i++) {
    const diff = differences.value[i]
    const distance = Math.sqrt(Math.pow(x - diff.x, 2) + Math.pow(y - diff.y, 2))
    
    if (distance < diff.size && !foundDifferences.value.some(f => f.index === i)) {
      foundDifferences.value.push({ index: i, x: diff.x, y: diff.y })
      ElMessage.success('找到一处不同！')
      
      if (foundDifferences.value.length === totalDifferences.value) {
        completeLevel()
      }
      return
    }
  }
  
  ElMessage.warning('这里没有不同哦')
}

const completeLevel = () => {
  if (timer.value) {
    clearInterval(timer.value)
  }
  
  // 计算得分
  const baseScore = 500
  const levelBonus = level.value * 100
  const timePenalty = Math.floor(elapsedTime.value / 5) * 10
  const hintPenalty = hintUsed.value * 50
  score.value += Math.max(100, baseScore + levelBonus - timePenalty - hintPenalty)
  
  showWin.value = true
}

const showHint = () => {
  if (hintUsed.value >= maxHints) return
  
  const unfound = differences.value.filter((_, index) => 
    !foundDifferences.value.some(f => f.index === index)
  )
  
  if (unfound.length > 0) {
    const hint = unfound[0]
    const index = differences.value.indexOf(hint)
    
    // 闪烁提示
    const canvas = canvasRefs.value[1]
    const ctx = canvas.getContext('2d')
    let count = 0
    const blinkInterval = setInterval(() => {
      ctx.strokeStyle = count % 2 === 0 ? '#ff0000' : 'transparent'
      ctx.lineWidth = 3
      ctx.beginPath()
      ctx.arc(hint.x, hint.y, hint.size + 5, 0, Math.PI * 2)
      ctx.stroke()
      
      count++
      if (count > 6) {
        clearInterval(blinkInterval)
        drawImage(ctx, 1)
      }
    }, 300)
    
    hintUsed.value++
  }
}

const nextLevel = () => {
  level.value++
  showWin.value = false
  foundDifferences.value = []
  initCanvas()
  
  elapsedTime.value = 0
  timer.value = setInterval(() => {
    elapsedTime.value++
  }, 1000)
}

const restartGame = async () => {
  if (isPlaying.value && elapsedTime.value > 0) {
    await saveResult(false)
  }
  startGame()
}

const saveResult = async (completed = true) => {
  if (score.value === 0 && elapsedTime.value === 0) return

  const timeSpent = gameStartTime.value ? Math.floor((Date.now() - gameStartTime.value) / 1000) : elapsedTime.value

  try {
    await submitGameRecord(4, {  // game_id: 4 (找不同)
      score: score.value,
      level_reached: level.value,
      time_spent: timeSpent,
      game_data: {
        difficulty: difficulty.value,
        hints_used: hintUsed.value,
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
.spot-difference-game {
  min-height: 100vh;
  background: linear-gradient(135deg, #ffeaa7 0%, #fdcb6e 100%);
  padding: 20px;
}

.game-header {
  text-align: center;
  color: #2d3436;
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
  max-width: 900px;
  margin: 0 auto;
}

.images-container {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
  margin-bottom: 20px;
}

.image-panel {
  background: white;
  border-radius: 15px;
  padding: 15px;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);

  h3 {
    text-align: center;
    margin: 0 0 15px;
    color: #303133;
  }
}

.canvas-container {
  position: relative;

  .game-canvas {
    width: 100%;
    border-radius: 10px;
    cursor: crosshair;
    border: 2px solid #e0e0e0;
  }

  .marker {
    position: absolute;
    width: 40px;
    height: 40px;
    border: 3px solid #67c23a;
    border-radius: 50%;
    transform: translate(-50%, -50%);
    pointer-events: none;
    animation: markFound 0.5s ease;
  }
}

.game-controls {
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

  .win-score {
    font-size: 24px;
    font-weight: bold;
    color: #67c23a;
    margin-top: 15px;
  }
}

@keyframes markFound {
  0% {
    transform: translate(-50%, -50%) scale(0);
    opacity: 0;
  }
  50% {
    transform: translate(-50%, -50%) scale(1.2);
  }
  100% {
    transform: translate(-50%, -50%) scale(1);
    opacity: 1;
  }
}
</style>
