import request from './request'

export const adminApi = {
    // ============ 统计相关 ============
    // 获取仪表盘统计数据
    getDashboardStats() {
        return request.get('/admin/stats/dashboard')
    },

    // 获取综合数据概览
    getStatsOverview() {
        return request.get('/admin/stats/overview')
    },

    // 获取用户增长数据
    getUserGrowth(days = 7) {
        return request.get('/admin/stats/user-growth', { params: { days } })
    },

    // 获取学习数据统计
    getLearningStats(days = 7) {
        return request.get('/admin/stats/learning', { params: { days } })
    },

    // 获取词库使用统计
    getWordbookUsage() {
        return request.get('/admin/stats/wordbook-usage')
    },

    // 获取热门词汇
    getHotWords(limit = 20) {
        return request.get('/admin/stats/hot-words', { params: { limit } })
    },

    // 获取学习排行榜
    getLearningRanking(days = 7, limit = 10) {
        return request.get('/admin/stats/learning-ranking', { params: { days, limit } })
    },

    // 获取最近活动
    getRecentActivities(limit = 10) {
        return request.get('/admin/stats/activities', { params: { limit } })
    },

    // ============ 用户管理 ============
    // 获取用户列表
    getUsers(params = {}) {
        return request.get('/admin/users', { params })
    },

    // 获取单个用户详情
    getUser(userId) {
        return request.get(`/admin/users/${userId}`)
    },

    // 更新用户信息
    updateUser(userId, data) {
        return request.put(`/admin/users/${userId}`, data)
    },

    // 切换用户状态（启用/禁用）
    toggleUserActive(userId) {
        return request.post(`/admin/users/${userId}/toggle-active`)
    },

    // 切换管理员权限
    toggleUserAdmin(userId) {
        return request.post(`/admin/users/${userId}/toggle-admin`)
    },

    // 重置用户密码
    resetUserPassword(userId, newPassword) {
        return request.post(`/admin/users/${userId}/reset-password`, { new_password: newPassword })
    },

    // 删除用户
    deleteUser(userId) {
        return request.delete(`/admin/users/${userId}`)
    },

    // ============ 词库管理 ============
    // 获取词库列表
    getWordbooks() {
        return request.get('/admin/wordbooks')
    },

    // 删除词库
    deleteWordbook(bookId) {
        return request.delete(`/admin/wordbooks/${bookId}`)
    },

    // 导入词库
    importWordbook(formData) {
        return request.post('/admin/wordbooks/import', formData, {
            headers: { 'Content-Type': 'multipart/form-data' }
        })
    },

    // ============ 笔记管理 ============
    // 获取笔记列表
    getNotes(params = {}) {
        return request.get('/admin/notes', { params })
    },

    // 删除笔记
    deleteNote(noteId) {
        return request.delete(`/admin/notes/${noteId}`)
    },

    // ============ 系统设置 ============
    // 获取系统设置
    getSettings() {
        return request.get('/admin/settings')
    },

    // 更新系统设置
    updateSettings(settings) {
        return request.put('/admin/settings', settings)
    },

    // 获取系统信息
    getSystemInfo() {
        return request.get('/admin/system-info')
    },

    // 清除缓存
    clearCache() {
        return request.post('/admin/clear-cache')
    },

    // 导出数据
    exportData() {
        return request.get('/admin/export', { responseType: 'blob' })
    },

    // ============ 编程学习管理 ============
    // 获取编程统计数据
    getProgrammingStats() {
        return request.get('/admin/programming/stats')
    },

    // 语言管理
    getProgrammingLanguages() {
        return request.get('/admin/programming/languages')
    },

    createProgrammingLanguage(data) {
        return request.post('/admin/programming/languages', data)
    },

    updateProgrammingLanguage(id, data) {
        return request.put(`/admin/programming/languages/${id}`, data)
    },

    // 课程管理
    getProgrammingCourses(languageId = null) {
        const params = languageId ? { language_id: languageId } : {}
        return request.get('/admin/programming/courses', { params })
    },

    createProgrammingCourse(data) {
        return request.post('/admin/programming/courses', data)
    },

    updateProgrammingCourse(id, data) {
        return request.put(`/admin/programming/courses/${id}`, data)
    },

    // 章节管理
    getProgrammingLessons(courseId) {
        return request.get(`/admin/programming/courses/${courseId}/lessons`)
    },

    getAllProgrammingLessons() {
        return request.get('/admin/programming/lessons')
    },

    createProgrammingLesson(data) {
        return request.post('/admin/programming/lessons', data)
    },

    updateProgrammingLesson(id, data) {
        return request.put(`/admin/programming/lessons/${id}`, data)
    },

    deleteProgrammingLesson(id) {
        return request.delete(`/admin/programming/lessons/${id}`)
    },

    // 练习题管理
    getProgrammingExercises(lessonId, type = null) {
        const params = { lesson_id: lessonId }
        if (type) params.type = type
        return request.get('/admin/programming/exercises', { params })
    },

    createProgrammingExercise(data) {
        return request.post('/admin/programming/exercises', data)
    },

    updateProgrammingExercise(id, data) {
        return request.put(`/admin/programming/exercises/${id}`, data)
    },

    deleteProgrammingExercise(id) {
        return request.delete(`/admin/programming/exercises/${id}`)
    }
}

export default adminApi
