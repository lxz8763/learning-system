import request from './request'

export const noteApi = {
    // 获取笔记列表
    getNotes(params) {
        return request.get('/notes/', { params })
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

    // AI 总结笔记
    summarizeNote(id) {
        return request.post(`/notes/${id}/summarize`)
    },

    // ==================== 类别管理 ====================

    // 获取所有类别
    getCategories() {
        return request.get('/notes/categories/list')
    },

    // 创建类别
    createCategory(data) {
        return request.post('/notes/categories/create', data)
    },

    // 更新类别
    updateCategory(id, data) {
        return request.put(`/notes/categories/${id}`, data)
    },

    // 删除类别
    deleteCategory(id) {
        return request.delete(`/notes/categories/${id}`)
    },

    // ==================== 标签管理 ====================

    // 获取所有标签
    getTags() {
        return request.get('/notes/tags/list')
    },

    // 创建标签
    createTag(data) {
        return request.post('/notes/tags/create', data)
    },

    // 更新标签
    updateTag(id, data) {
        return request.put(`/notes/tags/${id}`, data)
    },

    // 删除标签
    deleteTag(id) {
        return request.delete(`/notes/tags/${id}`)
    },

    // 获取笔记的标签
    getNoteTags(noteId) {
        return request.get(`/notes/${noteId}/tags`)
    },

    // 为笔记添加标签
    addTagToNote(noteId, tagId) {
        return request.post(`/notes/${noteId}/tags/${tagId}`)
    },

    // 从笔记移除标签
    removeTagFromNote(noteId, tagId) {
        return request.delete(`/notes/${noteId}/tags/${tagId}`)
    },

    // 获取某标签下的笔记
    getNotesByTag(tagId) {
        return request.get(`/notes/by-tag/${tagId}`)
    }
}
