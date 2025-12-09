import { ref } from 'vue'

// 音效状态
const soundEnabled = ref(localStorage.getItem('soundEnabled') !== 'false')
const musicEnabled = ref(localStorage.getItem('musicEnabled') !== 'false')
const soundVolume = ref(parseFloat(localStorage.getItem('soundVolume') || '0.5'))
const musicVolume = ref(parseFloat(localStorage.getItem('musicVolume') || '0.3'))

// 音效缓存
const soundCache = new Map()
const musicCache = new Map()

// 当前播放的背景音乐
let currentMusic = null

/**
 * 音效管理系统
 */
export function useSound() {
    /**
     * 播放音效
     */
    const playSound = (soundName, volume = 1.0) => {
        if (!soundEnabled.value) return

        try {
            let audio = soundCache.get(soundName)

            if (!audio) {
                audio = new Audio(`/sounds/${soundName}.mp3`)
                soundCache.set(soundName, audio)
            }

            // 克隆音频以支持重叠播放
            const soundClone = audio.cloneNode()
            soundClone.volume = soundVolume.value * volume
            soundClone.play().catch(() => {
                // 忽略播放失败
            })
        } catch (error) {
            console.warn('Sound play error:', error)
        }
    }

    /**
     * 播放背景音乐
     */
    const playMusic = (musicName, loop = true) => {
        if (!musicEnabled.value) return

        try {
            // 停止当前音乐
            stopMusic()

            let audio = musicCache.get(musicName)

            if (!audio) {
                audio = new Audio(`/music/${musicName}.mp3`)
                musicCache.set(musicName, audio)
            }

            audio.volume = musicVolume.value
            audio.loop = loop
            currentMusic = audio

            audio.play().catch(() => {
                // 忽略播放失败
            })
        } catch (error) {
            console.warn('Music play error:', error)
        }
    }

    /**
     * 停止背景音乐
     */
    const stopMusic = () => {
        if (currentMusic) {
            currentMusic.pause()
            currentMusic.currentTime = 0
            currentMusic = null
        }
    }

    /**
     * 暂停背景音乐
     */
    const pauseMusic = () => {
        if (currentMusic) {
            currentMusic.pause()
        }
    }

    /**
     * 恢复背景音乐
     */
    const resumeMusic = () => {
        if (currentMusic && musicEnabled.value) {
            currentMusic.play().catch(() => {
                // 忽略播放失败
            })
        }
    }

    /**
     * 切换音效开关
     */
    const toggleSound = () => {
        soundEnabled.value = !soundEnabled.value
        localStorage.setItem('soundEnabled', soundEnabled.value)

        if (soundEnabled.value) {
            playSound('click', 0.3)
        }
    }

    /**
     * 切换音乐开关
     */
    const toggleMusic = () => {
        musicEnabled.value = !musicEnabled.value
        localStorage.setItem('musicEnabled', musicEnabled.value)

        if (musicEnabled.value) {
            if (currentMusic) {
                resumeMusic()
            }
        } else {
            pauseMusic()
        }
    }

    /**
     * 设置音效音量
     */
    const setSoundVolume = (volume) => {
        soundVolume.value = Math.max(0, Math.min(1, volume))
        localStorage.setItem('soundVolume', soundVolume.value)
    }

    /**
     * 设置音乐音量
     */
    const setMusicVolume = (volume) => {
        musicVolume.value = Math.max(0, Math.min(1, volume))
        localStorage.setItem('musicVolume', musicVolume.value)

        if (currentMusic) {
            currentMusic.volume = musicVolume.value
        }
    }

    /**
     * 预加载音效
     */
    const preloadSounds = (soundNames) => {
        soundNames.forEach(name => {
            if (!soundCache.has(name)) {
                const audio = new Audio(`/sounds/${name}.mp3`)
                soundCache.set(name, audio)
            }
        })
    }

    /**
     * 预加载音乐
     */
    const preloadMusic = (musicNames) => {
        musicNames.forEach(name => {
            if (!musicCache.has(name)) {
                const audio = new Audio(`/music/${name}.mp3`)
                musicCache.set(name, audio)
            }
        })
    }

    return {
        // 状态
        soundEnabled,
        musicEnabled,
        soundVolume,
        musicVolume,

        // 音效方法
        playSound,
        toggleSound,
        setSoundVolume,
        preloadSounds,

        // 音乐方法
        playMusic,
        stopMusic,
        pauseMusic,
        resumeMusic,
        toggleMusic,
        setMusicVolume,
        preloadMusic
    }
}

/**
 * 游戏音效预设
 */
export const GAME_SOUNDS = {
    // 通用音效
    CLICK: 'click',
    SUCCESS: 'success',
    FAIL: 'fail',
    WIN: 'win',
    LOSE: 'lose',

    // 跑酷音效
    JUMP: 'jump',
    COIN: 'coin',
    HIT: 'hit',
    POWER_UP: 'power-up',
    COMBO: 'combo',

    // 其他游戏音效
    CARD_FLIP: 'card-flip',
    CARD_MATCH: 'card-match',
    MOVE: 'move',
    FILL: 'fill',
    NUMBER_PLACE: 'number-place'
}

/**
 * 游戏音乐预设
 */
export const GAME_MUSIC = {
    MENU: 'menu',
    PARKOUR: 'parkour',
    PUZZLE: 'puzzle',
    CASUAL: 'casual'
}
