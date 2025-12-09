import request from './request'

export const userApi = {
    // 获取当前用户信息
    getUserInfo() {
        return request.get('/users/me')
    },

    // 更新用户信息
    updateUserInfo(data) {
        return request.put('/users/me', data)
    },

    // 上传头像
    uploadAvatar(file) {
        const formData = new FormData()
        formData.append('file', file)
        return request.post('/users/me/avatar', formData, {
            headers: {
                'Content-Type': 'multipart/form-data'
            }
        })
    },

    // 修改密码
    changePassword(oldPassword, newPassword) {
        return request.put('/users/me/password', {
            old_password: oldPassword,
            new_password: newPassword
        })
    },

    // 获取学习统计
    getStats() {
        return request.get('/users/me/stats')
    },

    // 获取学习日历
    getStudyCalendar(year, month) {
        return request.get('/users/me/study-calendar', {
            params: { year, month }
        })
    }
}
