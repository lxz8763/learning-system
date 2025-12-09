<template>
  <div class="sound-settings">
    <el-button 
      :icon="soundEnabled ? 'VideoPlay' : 'VideoPause'" 
      circle 
      @click="showSettings = true"
      class="settings-trigger"
    />

    <el-dialog
      v-model="showSettings"
      title="音效设置"
      width="400px"
      @close="handleClose"
    >
      <div class="settings-content">
        <!-- 音效开关 -->
        <div class="setting-item">
          <div class="setting-label">
            <span>音效</span>
            <el-switch v-model="soundEnabled" @change="handleSoundToggle" />
          </div>
          <el-slider 
            v-model="soundVolumePercent" 
            :disabled="!soundEnabled"
            @change="handleSoundVolumeChange"
            :show-tooltip="true"
            :format-tooltip="(val) => `${val}%`"
          />
          <el-button 
            size="small" 
            @click="testSound"
            :disabled="!soundEnabled"
            class="test-btn"
          >
            测试音效
          </el-button>
        </div>

        <!-- 音乐开关 -->
        <div class="setting-item">
          <div class="setting-label">
            <span>背景音乐</span>
            <el-switch v-model="musicEnabled" @change="handleMusicToggle" />
          </div>
          <el-slider 
            v-model="musicVolumePercent" 
            :disabled="!musicEnabled"
            @change="handleMusicVolumeChange"
            :show-tooltip="true"
            :format-tooltip="(val) => `${val}%`"
          />
        </div>

        <!-- 音效说明 -->
        <div class="sound-info">
          <el-alert
            title="提示"
            type="info"
            :closable="false"
            show-icon
          >
            <p>🎵 音效包含按钮点击、游戏操作等反馈声音</p>
            <p>🎼 背景音乐会在游戏过程中循环播放</p>
            <p>💡 首次播放可能需要用户交互才能生效</p>
          </el-alert>
        </div>

        <!-- 音效列表 -->
        <div class="sound-list">
          <div class="sound-list-title">可用音效</div>
          <el-tag v-for="sound in availableSounds" :key="sound" size="small" class="sound-tag">
            {{ sound }}
          </el-tag>
        </div>
      </div>

      <template #footer>
        <el-button @click="resetSettings">恢复默认</el-button>
        <el-button type="primary" @click="showSettings = false">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, watch } from 'vue'
import { useSound, GAME_SOUNDS } from '../composables/useSound'

const {
  soundEnabled,
  musicEnabled,
  soundVolume,
  musicVolume,
  toggleSound,
  toggleMusic,
  setSoundVolume,
  setMusicVolume,
  playSound
} = useSound()

const showSettings = ref(false)

// 音量百分比（方便滑块使用）
const soundVolumePercent = ref(soundVolume.value * 100)
const musicVolumePercent = ref(musicVolume.value * 100)

// 同步音量值
watch(soundVolume, (val) => {
  soundVolumePercent.value = val * 100
})

watch(musicVolume, (val) => {
  musicVolumePercent.value = val * 100
})

// 可用音效列表
const availableSounds = computed(() => {
  return Object.values(GAME_SOUNDS)
})

// 处理音效开关
const handleSoundToggle = () => {
  toggleSound()
}

// 处理音乐开关
const handleMusicToggle = () => {
  toggleMusic()
}

// 处理音效音量变化
const handleSoundVolumeChange = (value) => {
  setSoundVolume(value / 100)
}

// 处理音乐音量变化
const handleMusicVolumeChange = (value) => {
  setMusicVolume(value / 100)
}

// 测试音效
const testSound = () => {
  playSound(GAME_SOUNDS.SUCCESS)
}

// 恢复默认设置
const resetSettings = () => {
  setSoundVolume(0.5)
  setMusicVolume(0.3)
  soundVolumePercent.value = 50
  musicVolumePercent.value = 30
  if (!soundEnabled.value) toggleSound()
  if (!musicEnabled.value) toggleMusic()
}

// 关闭对话框
const handleClose = () => {
  showSettings.value = false
}
</script>

<style lang="scss" scoped>
.sound-settings {
  .settings-trigger {
    position: fixed;
    bottom: 80px;
    right: 20px;
    z-index: 1000;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.15);

    &:hover {
      transform: scale(1.1);
    }
  }
}

.settings-content {
  .setting-item {
    margin-bottom: 30px;

    .setting-label {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 10px;
      font-weight: 500;
    }

    .test-btn {
      margin-top: 10px;
      width: 100%;
    }
  }

  .sound-info {
    margin: 20px 0;

    p {
      margin: 5px 0;
      font-size: 13px;
    }
  }

  .sound-list {
    margin-top: 20px;

    .sound-list-title {
      font-size: 14px;
      font-weight: 500;
      margin-bottom: 10px;
      color: #606266;
    }

    .sound-tag {
      margin: 5px;
    }
  }
}
</style>
