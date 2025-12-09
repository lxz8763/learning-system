<template>
  <transition name="achievement-pop">
    <div class="achievement-unlock" v-if="visible">
      <div class="achievement-content" :class="{ shake: isShaking }">
        <div class="achievement-icon">{{ achievement.icon }}</div>
        <div class="achievement-info">
          <div class="achievement-badge">🎉 成就解锁!</div>
          <div class="achievement-name">{{ achievement.name }}</div>
          <div class="achievement-desc">{{ achievement.description }}</div>
        </div>
        <div class="achievement-sparkles">
          <span v-for="i in 8" :key="i" class="sparkle" :style="getSparkleStyle(i)">✨</span>
        </div>
      </div>
      <div class="achievement-progress-bar"></div>
    </div>
  </transition>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const props = defineProps({
  achievement: {
    type: Object,
    required: true
  },
  duration: {
    type: Number,
    default: 4000
  }
})

const emit = defineEmits(['close'])

const visible = ref(false)
const isShaking = ref(false)

const getSparkleStyle = (index) => {
  const angle = (360 / 8) * index
  const radius = 80
  const x = Math.cos((angle * Math.PI) / 180) * radius
  const y = Math.sin((angle * Math.PI) / 180) * radius
  return {
    left: `calc(50% + ${x}px)`,
    top: `calc(50% + ${y}px)`,
    animationDelay: `${index * 0.1}s`
  }
}

onMounted(() => {
  // 播放音效
  playUnlockSound()
  
  // 显示动画
  setTimeout(() => {
    visible.value = true
    isShaking.value = true
    
    setTimeout(() => {
      isShaking.value = false
    }, 600)
  }, 100)

  // 自动关闭
  setTimeout(() => {
    visible.value = false
    setTimeout(() => {
      emit('close')
    }, 500)
  }, props.duration)
})

const playUnlockSound = () => {
  try {
    const audio = new Audio('/sounds/achievement-unlock.mp3')
    audio.volume = 0.5
    audio.play().catch(() => {
      // 忽略播放失败
    })
  } catch (error) {
    // 忽略音频错误
  }
}
</script>

<style lang="scss" scoped>
.achievement-unlock {
  position: fixed;
  top: 80px;
  right: 20px;
  z-index: 9999;
  pointer-events: none;
}

.achievement-content {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-radius: 15px;
  padding: 20px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.3);
  display: flex;
  align-items: center;
  gap: 15px;
  min-width: 350px;
  position: relative;
  overflow: hidden;

  &::before {
    content: '';
    position: absolute;
    top: 0;
    left: -100%;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, transparent, rgba(255, 255, 255, 0.3), transparent);
    animation: shine 2s infinite;
  }

  &.shake {
    animation: shake 0.6s;
  }
}

.achievement-icon {
  font-size: 50px;
  flex-shrink: 0;
  filter: drop-shadow(0 2px 4px rgba(0, 0, 0, 0.3));
  animation: bounce 0.6s ease-out;
}

.achievement-info {
  flex: 1;
  color: white;

  .achievement-badge {
    font-size: 12px;
    font-weight: bold;
    text-transform: uppercase;
    letter-spacing: 1px;
    margin-bottom: 5px;
    opacity: 0.9;
  }

  .achievement-name {
    font-size: 18px;
    font-weight: bold;
    margin-bottom: 5px;
  }

  .achievement-desc {
    font-size: 13px;
    opacity: 0.9;
  }
}

.achievement-sparkles {
  position: absolute;
  inset: 0;
  pointer-events: none;

  .sparkle {
    position: absolute;
    font-size: 16px;
    animation: sparkle 1.5s ease-out forwards;
  }
}

.achievement-progress-bar {
  height: 4px;
  background: rgba(255, 255, 255, 0.3);
  border-radius: 0 0 15px 15px;
  overflow: hidden;
  position: relative;

  &::after {
    content: '';
    position: absolute;
    top: 0;
    left: 0;
    width: 100%;
    height: 100%;
    background: linear-gradient(90deg, #ffd700, #ffed4e);
    transform: translateX(-100%);
    animation: progress 4s linear forwards;
  }
}

// 动画
.achievement-pop-enter-active,
.achievement-pop-leave-active {
  transition: all 0.5s cubic-bezier(0.68, -0.55, 0.265, 1.55);
}

.achievement-pop-enter-from {
  transform: translateX(400px) scale(0.8);
  opacity: 0;
}

.achievement-pop-leave-to {
  transform: translateY(-50px);
  opacity: 0;
}

@keyframes shake {
  0%, 100% { transform: translateX(0); }
  10%, 30%, 50%, 70%, 90% { transform: translateX(-5px) rotate(-2deg); }
  20%, 40%, 60%, 80% { transform: translateX(5px) rotate(2deg); }
}

@keyframes bounce {
  0%, 100% { transform: scale(1); }
  50% { transform: scale(1.2) rotate(5deg); }
}

@keyframes sparkle {
  0% {
    opacity: 0;
    transform: translate(0, 0) scale(0);
  }
  50% {
    opacity: 1;
  }
  100% {
    opacity: 0;
    transform: translate(var(--tx, 0), var(--ty, 0)) scale(1.5);
  }
}

@keyframes shine {
  to {
    left: 100%;
  }
}

@keyframes progress {
  to {
    transform: translateX(0);
  }
}

@media (max-width: 768px) {
  .achievement-unlock {
    right: 10px;
    left: 10px;
  }

  .achievement-content {
    min-width: auto;
  }
}
</style>
