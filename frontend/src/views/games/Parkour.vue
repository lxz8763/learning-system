<template>
  <div class="parkour-game">
    <div class="game-header">
      <el-button @click="goBack" text><el-icon><ArrowLeft /></el-icon> 返回</el-button>
      <h1>🏃 跑酷冒险</h1>
      <div class="game-info">
        <span class="score">得分: {{ score }}</span>
        <span class="coins">💰 {{ coins }}</span>
        <span class="distance">📏 {{ distance }}m</span>
        <span class="lives">❤️ {{ lives }}</span>
        <span class="combo" v-if="combo > 1">🔥 x{{ combo }}</span>
      </div>
    </div>

    <!-- 开始界面 -->
    <div class="game-status" v-if="!gameStarted">
      <div class="start-panel">
        <h2>跑酷冒险</h2>
        <p class="desc">跳跃躲避障碍物,收集金币!</p>
        <div class="controls-guide">
          <h3>操作说明</h3>
          <p>🎮 空格键 / 点击屏幕 - 跳跃</p>
          <p>⬆️ 向上键 - 跳跃</p>
          <p>⬇️ 向下键 - 滑铲</p>
          <p>🔥 连续收集金币获得连击加分!</p>
          <p>💎 蓝色宝石可获得护盾保护!</p>
        </div>
        <div class="best-score" v-if="bestScore > 0">
          <p>最高分: {{ bestScore }}</p>
        </div>
        <el-button type="primary" size="large" @click="startGame" class="start-btn">
          开始游戏
        </el-button>
      </div>
    </div>

    <!-- 游戏画布 -->
    <div v-else class="game-container">
      <canvas 
        ref="gameCanvas" 
        :width="canvasWidth" 
        :height="canvasHeight"
        @click="jump"
      ></canvas>
      
      <div class="game-controls-mobile">
        <el-button @click="jump" size="large" circle class="jump-btn">↑</el-button>
        <el-button @click="duck" size="large" circle class="duck-btn">↓</el-button>
      </div>
    </div>

    <!-- 游戏结束对话框 -->
    <el-dialog v-model="showGameOver" title="游戏结束" width="400px" :close-on-click-modal="false">
      <div class="gameover-panel">
        <div class="gameover-icon">💥</div>
        <p class="final-score">得分: {{ score }}</p>
        <p class="final-coins">💰 金币: {{ coins }}</p>
        <p class="final-distance">📏 距离: {{ distance }}m</p>
        <p class="max-combo" v-if="maxCombo > 1">🔥 最高连击: x{{ maxCombo }}</p>
        <p v-if="isNewRecord" class="new-record">🏆 新纪录!</p>
      </div>
      <template #footer>
        <el-button @click="restartGame">再玩一次</el-button>
        <el-button type="primary" @click="gameStarted = false; showGameOver = false">返回菜单</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRouter } from 'vue-router'
import { ArrowLeft } from '@element-plus/icons-vue'
import { submitGameRecord } from '@/api/games'
import { useSound, GAME_SOUNDS, GAME_MUSIC } from '@/composables/useSound'

const router = useRouter()
const { playSound, playMusic, stopMusic } = useSound()
const gameCanvas = ref(null)
const canvasWidth = ref(800)
const canvasHeight = ref(400)
const gameStarted = ref(false)
const showGameOver = ref(false)
const score = ref(0)
const coins = ref(0)
const distance = ref(0)
const lives = ref(3)
const combo = ref(0)
const maxCombo = ref(0)
const bestScore = ref(0)
const isNewRecord = ref(false)
const isPlaying = ref(false)
const gameStartTime = ref(null)

// 游戏状态
let ctx = null
let animationId = null
let gameSpeed = 6
let gravity = 0.8
let isJumping = false
let isDucking = false
let isSliding = false
let hasShield = false
let isInvincible = false
let shieldTimer = null
let comboTimer = null

// 玩家
const player = {
  x: 100,
  y: 300,
  width: 40,
  height: 60,
  velocityY: 0,
  ducking: false,
  animFrame: 0
}

// 障碍物和道具数组
const obstacles = []
const coinsList = []
const gemsList = []
const platformsList = []
let frameCount = 0
let obstacleFrequency = 90
let coinFrequency = 60

const startGame = () => {
  gameStarted.value = true
  isPlaying.value = true
  gameStartTime.value = Date.now()
  score.value = 0
  coins.value = 0
  distance.value = 0
  lives.value = 3
  combo.value = 0
  maxCombo.value = 0
  gameSpeed = 6
  isJumping = false
  isDucking = false
  isSliding = false
  hasShield = false
  isInvincible = false
  
  if (shieldTimer) clearTimeout(shieldTimer)
  if (comboTimer) clearTimeout(comboTimer)
  
  player.y = 300
  player.velocityY = 0
  player.ducking = false
  player.animFrame = 0
  
  obstacles.length = 0
  coinsList.length = 0
  gemsList.length = 0
  platformsList.length = 0
  frameCount = 0

  // 播放背景音乐
  playMusic(GAME_MUSIC.PARKOUR)
  
  setTimeout(() => {
    if (gameCanvas.value) {
      ctx = gameCanvas.value.getContext('2d')
      gameLoop()
    }
  }, 100)
}

const jump = () => {
  if (!isJumping && !isDucking) {
    player.velocityY = -15
    isJumping = true
    playSound(GAME_SOUNDS.JUMP, 0.4)
  }
}

const duck = () => {
  if (!isSliding) {
    if (isJumping) {
      player.velocityY = 10
    }
    isSliding = true
    player.ducking = true
    player.height = 40
    player.y = canvasHeight.value * 0.82 - 40
    
    setTimeout(() => {
      isSliding = false
      player.ducking = false
      player.height = 60
      if (!isJumping) {
        player.y = canvasHeight.value * 0.82 - 60
      }
    }, 400)
  }
}

const handleKeyDown = (e) => {
  if (!gameStarted.value || showGameOver.value) return
  
  if (e.code === 'Space' || e.code === 'ArrowUp') {
    e.preventDefault()
    jump()
  } else if (e.code === 'ArrowDown') {
    e.preventDefault()
    duck()
  }
}

const gameLoop = () => {
  if (!ctx) return
  
  // 清空画布
  ctx.clearRect(0, 0, canvasWidth.value, canvasHeight.value)
  
  // 绘制背景
  drawBackground()
  
  // 绘制平台
  updatePlatforms()
  drawPlatforms()
  
  // 更新和绘制玩家
  updatePlayer()
  drawPlayer()
  
  // 更新和绘制障碍物
  updateObstacles()
  drawObstacles()
  
  // 更新和绘制金币
  updateCoins()
  drawCoins()
  
  // 更新和绘制宝石
  updateGems()
  drawGems()
  
  // 绘制特效
  drawEffects()
  
  // 碰撞检测
  const collisionResult = checkCollision()
  if (collisionResult === 'obstacle' && !isInvincible) {
    playSound(GAME_SOUNDS.HIT, 0.5)
    if (hasShield) {
      // 有护盾,只移除护盾并给予无敌时间
      hasShield = false
      isInvincible = true
      setTimeout(() => {
        isInvincible = false
      }, 1000)
    } else {
      // 扣除生命
      lives.value--
      if (lives.value <= 0) {
        gameOver()
        return
      }
      // 受伤后给予2秒无敌时间和护盾效果
      isInvincible = true
      hasShield = true
      if (shieldTimer) clearTimeout(shieldTimer)
      shieldTimer = setTimeout(() => {
        hasShield = false
      }, 2000)
      setTimeout(() => {
        isInvincible = false
      }, 2000)
    }
  }
  
  // 更新得分和距离
  score.value += 1
  distance.value = Math.floor(score.value / 10)
  
  // 逐渐加速
  if (frameCount % 500 === 0) {
    gameSpeed += 0.5
  }
  
  frameCount++
  player.animFrame++
  animationId = requestAnimationFrame(gameLoop)
}

const drawBackground = () => {
  // 天空
  ctx.fillStyle = '#87CEEB'
  ctx.fillRect(0, 0, canvasWidth.value, canvasHeight.value * 0.7)
  
  // 地面
  ctx.fillStyle = '#8B4513'
  ctx.fillRect(0, canvasHeight.value * 0.85, canvasWidth.value, canvasHeight.value * 0.15)
  
  // 草地
  ctx.fillStyle = '#228B22'
  ctx.fillRect(0, canvasHeight.value * 0.82, canvasWidth.value, canvasHeight.value * 0.03)
  
  // 云朵
  const cloudOffset = (frameCount * 0.5) % (canvasWidth.value + 100)
  ctx.fillStyle = 'rgba(255, 255, 255, 0.8)'
  ctx.beginPath()
  ctx.arc(cloudOffset - 100, 60, 20, 0, Math.PI * 2)
  ctx.arc(cloudOffset - 80, 55, 25, 0, Math.PI * 2)
  ctx.arc(cloudOffset - 60, 60, 20, 0, Math.PI * 2)
  ctx.fill()
  
  ctx.beginPath()
  ctx.arc(cloudOffset + 200, 100, 25, 0, Math.PI * 2)
  ctx.arc(cloudOffset + 225, 95, 30, 0, Math.PI * 2)
  ctx.arc(cloudOffset + 250, 100, 25, 0, Math.PI * 2)
  ctx.fill()
}

const updatePlayer = () => {
  // 应用重力
  player.velocityY += gravity
  player.y += player.velocityY
  
  // 检查平台碰撞
  let onPlatform = false
  for (let platform of platformsList) {
    // 玩家从上方落到平台上
    if (player.x + player.width > platform.x + 5 &&
        player.x < platform.x + platform.width - 5 &&
        player.velocityY >= 0) {
      
      // 玩家底部接触平台顶部
      if (player.y + player.height >= platform.y &&
          player.y + player.height <= platform.y + platform.height + 10) {
        player.y = platform.y - player.height
        player.velocityY = 0
        isJumping = false
        onPlatform = true
        break
      }
    }
    
    // 玩家从下方向上跳时,头部碰到平台底部
    if (player.x + player.width > platform.x + 5 &&
        player.x < platform.x + platform.width - 5 &&
        player.velocityY < 0) {
      
      if (player.y <= platform.y + platform.height &&
          player.y >= platform.y) {
        player.y = platform.y + platform.height
        player.velocityY = 0
        break
      }
    }
  }
  
  // 地面碰撞
  const groundY = canvasHeight.value * 0.82 - player.height
  if (!onPlatform && player.y >= groundY) {
    player.y = groundY
    player.velocityY = 0
    isJumping = false
  }
}

const drawPlayer = () => {
  ctx.save()
  
  // 无敌闪烁效果
  if (isInvincible && Math.floor(frameCount / 5) % 2 === 0) {
    ctx.globalAlpha = 0.5
  }
  
  // 护盾效果
  if (hasShield) {
    ctx.strokeStyle = 'rgba(100, 200, 255, 0.6)'
    ctx.lineWidth = 3
    ctx.beginPath()
    ctx.arc(player.x + player.width / 2, player.y + player.height / 2, 35 + Math.sin(frameCount * 0.1) * 3, 0, Math.PI * 2)
    ctx.stroke()
    
    // 内圈
    ctx.strokeStyle = 'rgba(150, 220, 255, 0.4)'
    ctx.lineWidth = 2
    ctx.beginPath()
    ctx.arc(player.x + player.width / 2, player.y + player.height / 2, 30 + Math.sin(frameCount * 0.15) * 3, 0, Math.PI * 2)
    ctx.stroke()
  }
  
  // 身体
  const bodyColor = hasShield ? '#87CEEB' : '#FF6B6B'
  ctx.fillStyle = bodyColor
  ctx.fillRect(player.x, player.y, player.width, player.height)
  
  // 头部细节
  ctx.fillStyle = '#FF8888'
  ctx.fillRect(player.x + 5, player.y + 5, 30, 25)
  
  // 眼睛 - 动画效果
  const eyeY = player.y + 12 + Math.sin(player.animFrame * 0.3) * 2
  ctx.fillStyle = 'white'
  ctx.fillRect(player.x + 18, eyeY, 10, 8)
  ctx.fillRect(player.x + 8, eyeY, 6, 6)
  
  ctx.fillStyle = 'black'
  ctx.fillRect(player.x + 20, eyeY + 2, 4, 4)
  ctx.fillRect(player.x + 9, eyeY + 1, 3, 3)
  
  // 嘴巴
  ctx.strokeStyle = 'black'
  ctx.lineWidth = 2
  ctx.beginPath()
  if (player.ducking || isSliding) {
    ctx.moveTo(player.x + 10, player.y + 28)
    ctx.lineTo(player.x + 25, player.y + 28)
  } else {
    ctx.arc(player.x + 20, player.y + 25, 8, 0.2, Math.PI - 0.2)
  }
  ctx.stroke()
  
  // 手臂 - 跑步动画
  if (!player.ducking) {
    const armSwing = Math.sin(player.animFrame * 0.2) * 10
    ctx.fillStyle = bodyColor
    // 左臂
    ctx.fillRect(player.x - 5, player.y + 35 + armSwing, 8, 20)
    // 右臂
    ctx.fillRect(player.x + player.width - 3, player.y + 35 - armSwing, 8, 20)
  }
  
  // 腿部 - 跑步动画
  const legSwing = Math.sin(player.animFrame * 0.3) * 8
  ctx.fillStyle = '#FF4444'
  if (player.ducking) {
    // 滑铲姿势
    ctx.fillRect(player.x + 5, player.y + 30, 12, 8)
    ctx.fillRect(player.x + 22, player.y + 32, 12, 8)
  } else {
    // 跑步姿势
    ctx.fillRect(player.x + 8, player.y + player.height - 2, 10, 15 - legSwing)
    ctx.fillRect(player.x + 22, player.y + player.height - 2, 10, 15 + legSwing)
  }
  
  ctx.restore()
}

const updateObstacles = () => {
  // 生成新障碍物
  if (frameCount % obstacleFrequency === 0) {
    const rand = Math.random()
    let type, height, width
    
    if (rand > 0.7) {
      type = 'bird'
      height = 30
      width = 35
    } else if (rand > 0.4) {
      type = 'cactus'
      height = 60
      width = 30
    } else {
      type = 'stone'
      height = 40
      width = 35
    }
    
    obstacles.push({
      x: canvasWidth.value,
      y: type === 'bird' ? canvasHeight.value * 0.5 : canvasHeight.value * 0.82 - height,
      width: width,
      height: height,
      type: type,
      animFrame: 0
    })
  }
  
  // 更新位置
  for (let i = obstacles.length - 1; i >= 0; i--) {
    obstacles[i].x -= gameSpeed
    obstacles[i].animFrame++
    
    // 移除屏幕外的障碍物
    if (obstacles[i].x + obstacles[i].width < 0) {
      obstacles.splice(i, 1)
    }
  }
}

const drawObstacles = () => {
  obstacles.forEach(obstacle => {
    if (obstacle.type === 'cactus') {
      // 仙人掌
      ctx.fillStyle = '#2D5016'
      ctx.fillRect(obstacle.x + 10, obstacle.y, 10, obstacle.height)
      ctx.fillRect(obstacle.x, obstacle.y + 15, 10, 20)
      ctx.fillRect(obstacle.x + 20, obstacle.y + 20, 10, 15)
      
      // 刺
      ctx.fillStyle = '#1a3009'
      for (let i = 0; i < 5; i++) {
        ctx.fillRect(obstacle.x + 8, obstacle.y + i * 12, 3, 3)
        ctx.fillRect(obstacle.x + 17, obstacle.y + i * 12 + 5, 3, 3)
      }
    } else if (obstacle.type === 'bird') {
      // 飞鸟 - 带动画
      const wingAngle = Math.sin(obstacle.animFrame * 0.3) * 0.3
      ctx.fillStyle = '#8B4513'
      
      // 身体
      ctx.beginPath()
      ctx.ellipse(obstacle.x + 17, obstacle.y + 15, 15, 10, 0, 0, Math.PI * 2)
      ctx.fill()
      
      // 头
      ctx.beginPath()
      ctx.arc(obstacle.x + 28, obstacle.y + 12, 8, 0, Math.PI * 2)
      ctx.fill()
      
      // 眼睛
      ctx.fillStyle = 'white'
      ctx.beginPath()
      ctx.arc(obstacle.x + 30, obstacle.y + 11, 3, 0, Math.PI * 2)
      ctx.fill()
      ctx.fillStyle = 'black'
      ctx.beginPath()
      ctx.arc(obstacle.x + 31, obstacle.y + 11, 1.5, 0, Math.PI * 2)
      ctx.fill()
      
      // 翅膀
      ctx.fillStyle = '#A0522D'
      ctx.save()
      ctx.translate(obstacle.x + 10, obstacle.y + 15)
      ctx.rotate(wingAngle)
      ctx.fillRect(-10, -5, 15, 3)
      ctx.restore()
      
      ctx.save()
      ctx.translate(obstacle.x + 24, obstacle.y + 15)
      ctx.rotate(-wingAngle)
      ctx.fillRect(-5, -5, 15, 3)
      ctx.restore()
    } else {
      // 石头 - 更立体
      ctx.fillStyle = '#696969'
      ctx.beginPath()
      ctx.moveTo(obstacle.x + obstacle.width / 2, obstacle.y)
      ctx.lineTo(obstacle.x + obstacle.width, obstacle.y + obstacle.height)
      ctx.lineTo(obstacle.x, obstacle.y + obstacle.height)
      ctx.closePath()
      ctx.fill()
      
      // 高光
      ctx.fillStyle = '#A9A9A9'
      ctx.beginPath()
      ctx.moveTo(obstacle.x + obstacle.width / 2, obstacle.y + 5)
      ctx.lineTo(obstacle.x + obstacle.width / 2 + 10, obstacle.y + obstacle.height - 5)
      ctx.lineTo(obstacle.x + 5, obstacle.y + obstacle.height - 5)
      ctx.closePath()
      ctx.fill()
    }
  })
}

const updateCoins = () => {
  // 生成金币
  if (frameCount % coinFrequency === 0 && Math.random() > 0.3) {
    const y = canvasHeight.value * 0.4 + Math.random() * 100
    coinsList.push({
      x: canvasWidth.value,
      y: y,
      width: 20,
      height: 20,
      collected: false
    })
  }
  
  // 更新位置
  for (let i = coinsList.length - 1; i >= 0; i--) {
    coinsList[i].x -= gameSpeed
    
    // 移除屏幕外的金币
    if (coinsList[i].x + coinsList[i].width < 0) {
      coinsList.splice(i, 1)
    }
  }
}

const drawCoins = () => {
  coinsList.forEach(coin => {
    if (!coin.collected) {
      // 旋转动画
      const rotation = (frameCount * 0.1) % (Math.PI * 2)
      ctx.save()
      ctx.translate(coin.x + 10, coin.y + 10)
      ctx.rotate(rotation)
      
      ctx.fillStyle = '#FFD700'
      ctx.beginPath()
      ctx.ellipse(0, 0, 10, 8, 0, 0, Math.PI * 2)
      ctx.fill()
      
      ctx.strokeStyle = '#FFA500'
      ctx.lineWidth = 2
      ctx.stroke()
      
      // 光芒效果
      ctx.strokeStyle = 'rgba(255, 215, 0, 0.5)'
      ctx.lineWidth = 1
      for (let i = 0; i < 4; i++) {
        ctx.beginPath()
        ctx.moveTo(0, 0)
        const angle = (Math.PI / 2) * i + rotation
        ctx.lineTo(Math.cos(angle) * 15, Math.sin(angle) * 15)
        ctx.stroke()
      }
      
      ctx.restore()
    }
  })
}

const updateGems = () => {
  // 生成宝石
  if (frameCount % 300 === 0 && Math.random() > 0.5) {
    const y = canvasHeight.value * 0.3 + Math.random() * 150
    gemsList.push({
      x: canvasWidth.value,
      y: y,
      width: 25,
      height: 25,
      collected: false
    })
  }
  
  // 更新位置
  for (let i = gemsList.length - 1; i >= 0; i--) {
    gemsList[i].x -= gameSpeed
    
    if (gemsList[i].x + gemsList[i].width < 0) {
      gemsList.splice(i, 1)
    }
  }
}

const drawGems = () => {
  gemsList.forEach(gem => {
    if (!gem.collected) {
      ctx.save()
      ctx.translate(gem.x + 12, gem.y + 12)
      
      // 钻石形状
      ctx.fillStyle = '#00CED1'
      ctx.beginPath()
      ctx.moveTo(0, -12)
      ctx.lineTo(8, 0)
      ctx.lineTo(0, 12)
      ctx.lineTo(-8, 0)
      ctx.closePath()
      ctx.fill()
      
      ctx.fillStyle = '#87CEEB'
      ctx.beginPath()
      ctx.moveTo(0, -12)
      ctx.lineTo(4, -6)
      ctx.lineTo(0, 0)
      ctx.lineTo(-4, -6)
      ctx.closePath()
      ctx.fill()
      
      // 光芒
      ctx.strokeStyle = 'rgba(0, 206, 209, 0.6)'
      ctx.lineWidth = 2
      ctx.beginPath()
      ctx.arc(0, 0, 15 + Math.sin(frameCount * 0.1) * 3, 0, Math.PI * 2)
      ctx.stroke()
      
      ctx.restore()
    }
  })
}

const updatePlatforms = () => {
  // 生成平台
  if (frameCount % 200 === 0 && Math.random() > 0.6) {
    platformsList.push({
      x: canvasWidth.value,
      y: canvasHeight.value * 0.6 + Math.random() * 50,
      width: 80 + Math.random() * 60,
      height: 15
    })
  }
  
  // 更新位置
  for (let i = platformsList.length - 1; i >= 0; i--) {
    platformsList[i].x -= gameSpeed
    
    if (platformsList[i].x + platformsList[i].width < 0) {
      platformsList.splice(i, 1)
    }
  }
}

const drawPlatforms = () => {
  platformsList.forEach(platform => {
    // 平台
    ctx.fillStyle = '#8B4513'
    ctx.fillRect(platform.x, platform.y, platform.width, platform.height)
    
    // 草地装饰
    ctx.fillStyle = '#228B22'
    ctx.fillRect(platform.x, platform.y - 3, platform.width, 3)
    
    // 阴影
    ctx.fillStyle = 'rgba(0, 0, 0, 0.2)'
    ctx.fillRect(platform.x, platform.y + platform.height, platform.width, 3)
  })
}

const drawEffects = () => {
  // 连击文字
  if (combo.value > 1) {
    ctx.save()
    ctx.font = 'bold 24px Arial'
    ctx.fillStyle = '#FF4500'
    ctx.strokeStyle = 'white'
    ctx.lineWidth = 3
    const text = `COMBO x${combo.value}!`
    ctx.strokeText(text, canvasWidth.value / 2 - 60, 50)
    ctx.fillText(text, canvasWidth.value / 2 - 60, 50)
    ctx.restore()
  }
  
  // 速度线
  if (gameSpeed > 8) {
    ctx.strokeStyle = 'rgba(255, 255, 255, 0.3)'
    ctx.lineWidth = 2
    for (let i = 0; i < 5; i++) {
      const y = Math.random() * canvasHeight.value
      const offset = (frameCount * gameSpeed) % 100
      ctx.beginPath()
      ctx.moveTo(canvasWidth.value - offset - i * 150, y)
      ctx.lineTo(canvasWidth.value - offset - i * 150 - 50, y)
      ctx.stroke()
    }
  }
}

const checkCollision = () => {
  // 检查障碍物碰撞
  for (let obstacle of obstacles) {
    if (player.x < obstacle.x + obstacle.width - 5 &&
        player.x + player.width > obstacle.x + 5 &&
        player.y < obstacle.y + obstacle.height - 5 &&
        player.y + player.height > obstacle.y + 5) {
      // 标记障碍物已碰撞,避免重复判定
      if (!obstacle.hit) {
        obstacle.hit = true
        return 'obstacle'
      }
    }
  }
  
  // 检查金币收集
  for (let coin of coinsList) {
    if (!coin.collected &&
        player.x < coin.x + coin.width &&
        player.x + player.width > coin.x &&
        player.y < coin.y + coin.height &&
        player.y + player.height > coin.y) {
      coin.collected = true
      coins.value += 1
      combo.value += 1
      if (combo.value > maxCombo.value) {
        maxCombo.value = combo.value
      }
      score.value += 50 * combo.value
      
      // 播放金币音效
      playSound(GAME_SOUNDS.COIN, 0.4)
      if (combo.value > 2) {
        playSound(GAME_SOUNDS.COMBO, 0.3)
      }
      
      // 重置连击计时器
      if (comboTimer) clearTimeout(comboTimer)
      comboTimer = setTimeout(() => {
        combo.value = 0
      }, 2000)
    }
  }
  
  // 检查宝石收集
  for (let gem of gemsList) {
    if (!gem.collected &&
        player.x < gem.x + gem.width &&
        player.x + player.width > gem.x &&
        player.y < gem.y + gem.height &&
        player.y + player.height > gem.y) {
      gem.collected = true
      score.value += 200
      hasShield = true
      
      // 播放道具音效
      playSound(GAME_SOUNDS.POWER_UP, 0.5)
      
      if (shieldTimer) clearTimeout(shieldTimer)
      shieldTimer = setTimeout(() => {
        hasShield = false
      }, 5000)
    }
  }
  
  return null
}

const gameOver = () => {
  if (animationId) {
    cancelAnimationFrame(animationId)
  }

  // 停止背景音乐并播放失败音效
  stopMusic()
  playSound(GAME_SOUNDS.LOSE, 0.6)
  
  isNewRecord.value = score.value > bestScore.value
  if (isNewRecord.value) {
    bestScore.value = score.value
    localStorage.setItem('parkour-best-score', bestScore.value.toString())
    playSound(GAME_SOUNDS.WIN, 0.5)
  }
  
  showGameOver.value = true
  saveResult()
}

const saveResult = async () => {
  if (!isPlaying.value) return
  
  const timeSpent = gameStartTime.value ? Math.floor((Date.now() - gameStartTime.value) / 1000) : 0
  
  try {
    await submitGameRecord(9, {  // game_id: 9 (跑酷冒险)
      score: score.value,
      level_reached: Math.floor(distance.value / 100) + 1,
      time_spent: timeSpent,
      game_data: {
        coins: coins.value,
        distance: distance.value,
        speed: gameSpeed.toFixed(1),
        max_combo: maxCombo.value
      }
    })
    isPlaying.value = false
  } catch (error) {
    console.error('提交记录失败:', error)
  }
}

const restartGame = () => {
  showGameOver.value = false
  startGame()
}

const goBack = async () => {
  if (isPlaying.value) {
    if (animationId) {
      cancelAnimationFrame(animationId)
    }
    await saveResult()
  }
  router.push('/games')
}

onMounted(() => {
  window.addEventListener('keydown', handleKeyDown)
  
  // 加载最高分
  const saved = localStorage.getItem('parkour-best-score')
  if (saved) {
    bestScore.value = parseInt(saved)
  }
})

onUnmounted(() => {
  window.removeEventListener('keydown', handleKeyDown)
  if (animationId) {
    cancelAnimationFrame(animationId)
  }
})
</script>

<style lang="scss" scoped>
.parkour-game {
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
    gap: 20px;
    font-size: 18px;
    margin-top: 15px;
    flex-wrap: wrap;

    span {
      background: rgba(255, 255, 255, 0.3);
      padding: 8px 16px;
      border-radius: 20px;
      backdrop-filter: blur(10px);
      
      &.combo {
        background: linear-gradient(135deg, #FF6B6B 0%, #FF8E53 100%);
        animation: pulse 0.5s ease-in-out infinite;
      }
      
      &.lives {
        font-size: 20px;
      }
    }
  }
  
  @keyframes pulse {
    0%, 100% { transform: scale(1); }
    50% { transform: scale(1.1); }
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
    font-size: 32px;
  }

  .desc {
    color: #606266;
    margin: 10px 0 30px;
    font-size: 16px;
  }

  .controls-guide {
    background: #f5f7fa;
    padding: 20px;
    border-radius: 10px;
    margin-bottom: 20px;

    h3 {
      color: #303133;
      margin: 0 0 15px;
    }

    p {
      margin: 8px 0;
      color: #606266;
      font-size: 14px;
    }
  }

  .best-score {
    margin: 20px 0;
    
    p {
      font-size: 20px;
      font-weight: bold;
      color: #409eff;
    }
  }

  .start-btn {
    min-width: 160px;
  }
}

.game-container {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 20px;
}

canvas {
  background: white;
  border-radius: 15px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.2);
  cursor: pointer;
}

.game-controls-mobile {
  display: flex;
  gap: 20px;

  .jump-btn, .duck-btn {
    width: 70px;
    height: 70px;
    font-size: 28px;
    background: white;
    border: 3px solid #409eff;
    color: #409eff;

    &:hover {
      background: #409eff;
      color: white;
    }

    &:active {
      transform: scale(0.95);
    }
  }
}

.gameover-panel {
  text-align: center;

  .gameover-icon {
    font-size: 80px;
    margin-bottom: 20px;
  }

  p {
    font-size: 18px;
    margin: 10px 0;
    color: #606266;
  }

  .final-score {
    font-size: 24px;
    font-weight: bold;
    color: #409eff;
  }
  
  .max-combo {
    font-size: 18px;
    color: #FF6B6B;
    font-weight: bold;
  }

  .new-record {
    color: #f56c6c;
    font-weight: bold;
    font-size: 20px;
    margin-top: 15px;
  }
}
</style>
