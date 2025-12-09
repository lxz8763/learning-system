import request from './request'

export const authApi = {
    // 登录
    login(username, password) {
        const formData = new FormData()
        formData.append('username', username)
        formData.append('password', password)
        return request.post('/auth/login', formData)
    },

    // 注册
    register(userData) {
        return request.post('/auth/register', userData)
    },

    // 获取当前用户信息
    getUserInfo() {
        return request.get('/users/me')
    },

    // 更新用户信息
    updateUserInfo(data) {
        return request.put('/users/me', data)
    }
}
