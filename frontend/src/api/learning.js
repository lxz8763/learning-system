import request from './request'

export const learningApi = {
    // 获取每日任务
    getDailyTask() {
        return request.get('/learning/daily-task')
    },

    // 更新每日任务
    updateDailyTask(data) {
        return request.put('/learning/daily-task', data)
    },

    // 打卡
    checkIn() {
        return request.post('/learning/check-in')
    },

    // 记录学习时长
    recordDuration(minutes) {
        return request.post('/learning/record-duration', null, { params: { minutes } })
    },

    // 获取待办事项
    getTodos(todoType = null, queryDate = null, showAll = false) {
        const params = {}
        if (todoType) params.todo_type = todoType
        if (queryDate) params.query_date = queryDate
        if (showAll) params.show_all = true
        return request.get('/learning/todos', { params })
    },

    // 创建待办事项
    createTodo(data) {
        return request.post('/learning/todos', data)
    },

    // 更新待办事项
    updateTodo(id, data) {
        return request.put(`/learning/todos/${id}`, data)
    },

    // 删除待办事项
    deleteTodo(id) {
        return request.delete(`/learning/todos/${id}`)
    },

    // 获取待办统计
    getTodoStats() {
        return request.get('/learning/todos/stats')
    }
}

// ==================== 学习笔记 API ====================
export const notesApi = {
    // 获取笔记列表
    getNotes(params = {}) {
        return request.get('/notes/', { params })
    },

    // 获取笔记统计
    getNoteCount() {
        return request.get('/notes/count')
    },

    // 获取单个笔记
    getNote(id) {
        return request.get(`/notes/${id}`)
    },

    // 创建笔记
    createNote(data) {
        return request.post('/notes/', data)
    },

    // 更新笔记
    updateNote(id, data) {
        return request.put(`/notes/${id}`, data)
    },

    // 删除笔记
    deleteNote(id) {
        return request.delete(`/notes/${id}`)
    },

    // 切换收藏状态
    toggleStar(id) {
        return request.put(`/notes/${id}/star`)
    },

    // AI 助手
    aiAssist(data) {
        return request.post('/notes/ai-assist', data)
    },

    // 生成笔记摘要
    generateSummary(id) {
        return request.post(`/notes/${id}/generate-summary`)
    }
}
