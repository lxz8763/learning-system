import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { authApi } from '@/api/auth'

export const useUserStore = defineStore('user', () => {
    // 状态
    const token = ref(localStorage.getItem('token') || '')
    const userInfo = ref(JSON.parse(localStorage.getItem('userInfo') || 'null'))

    // 计算属性
    const isLoggedIn = computed(() => !!token.value)

    // 方法
    const login = async (username, password) => {
        try {
            const response = await authApi.login(username, password)
            token.value = response.access_token
            localStorage.setItem('token', response.access_token)

            // 获取用户信息
            await fetchUserInfo()

            return { success: true }
        } catch (error) {
            return { success: false, message: error.response?.data?.detail || '登录失败' }
        }
    }

    const register = async (userData) => {
        try {
            await authApi.register(userData)
            return { success: true }
        } catch (error) {
            return { success: false, message: error.response?.data?.detail || '注册失败' }
        }
    }

    const fetchUserInfo = async () => {
        try {
            const response = await authApi.getUserInfo()
            userInfo.value = response
            localStorage.setItem('userInfo', JSON.stringify(response))
        } catch (error) {
            console.error('获取用户信息失败', error)
        }
    }

    const logout = () => {
        token.value = ''
        userInfo.value = null
        localStorage.removeItem('token')
        localStorage.removeItem('userInfo')
    }

    return {
        token,
        userInfo,
        isLoggedIn,
        login,
        register,
        fetchUserInfo,
        logout
    }
})
