import { createApp } from 'vue'
import AchievementUnlock from '@/components/AchievementUnlock.vue'

/**
 * 成就管理器
 */
class AchievementManager {
    constructor() {
        this.queue = []
        this.isShowing = false
    }

    /**
     * 显示成就解锁动画
     * @param {Object} achievement - 成就对象 { name, description, icon }
     */
    show(achievement) {
        this.queue.push(achievement)

        if (!this.isShowing) {
            this.showNext()
        }
    }

    /**
     * 显示下一个成就
     */
    showNext() {
        if (this.queue.length === 0) {
            this.isShowing = false
            return
        }

        this.isShowing = true
        const achievement = this.queue.shift()

        // 创建容器
        const container = document.createElement('div')
        container.id = 'achievement-unlock-container'
        document.body.appendChild(container)

        // 创建组件实例
        const app = createApp(AchievementUnlock, {
            achievement,
            onClose: () => {
                // 移除组件和容器
                app.unmount()
                document.body.removeChild(container)

                // 显示下一个
                setTimeout(() => {
                    this.showNext()
                }, 300)
            }
        })

        app.mount(container)
    }

    /**
     * 清空队列
     */
    clear() {
        this.queue = []
        this.isShowing = false
    }
}

// 全局单例
const achievementManager = new AchievementManager()

export default achievementManager

/**
 * 便捷方法：显示成就解锁
 * @param {Object} achievement - 成就对象
 */
export function showAchievement(achievement) {
    achievementManager.show(achievement)
}

/**
 * 便捷方法：批量显示成就
 * @param {Array} achievements - 成就数组
 */
export function showAchievements(achievements) {
    achievements.forEach(achievement => {
        achievementManager.show(achievement)
    })
}
