import request from './request'

export const programmingApi = {
    // ==================== 语言相关 ====================

    // 获取所有编程语言
    getLanguages() {
        return request.get('/programming/languages')
    },

    // 获取单个语言详情
    getLanguage(slug) {
        return request.get(`/programming/languages/${slug}`)
    },

    // ==================== 课程相关 ====================

    // 获取某语言的所有课程
    getCourses(languageSlug) {
        return request.get(`/programming/languages/${languageSlug}/courses`)
    },

    // 获取课程详情
    getCourse(courseId) {
        return request.get(`/programming/courses/${courseId}`)
    },

    // ==================== 章节相关 ====================

    // 获取课程的所有章节
    getLessons(courseId) {
        return request.get(`/programming/courses/${courseId}/lessons`)
    },

    // 获取章节详情
    getLesson(lessonId) {
        return request.get(`/programming/lessons/${lessonId}`)
    },

    // ==================== 练习题相关 ====================

    // 获取章节的练习题
    getExercises(lessonId) {
        return request.get(`/programming/lessons/${lessonId}/exercises`)
    },

    // 获取练习题详情
    getExercise(exerciseId) {
        return request.get(`/programming/exercises/${exerciseId}`)
    },

    // 提交练习答案
    submitExercise(exerciseId, answer) {
        return request.post(`/programming/exercises/${exerciseId}/submit`, { answer })
    },

    // ==================== 进度相关 ====================

    // 更新学习进度
    updateProgress(lessonId, completed = false) {
        return request.post('/programming/progress/update', { lesson_id: lessonId, completed })
    },

    // 获取学习统计
    getProgressStats() {
        return request.get('/programming/progress/stats')
    },

    // ==================== 代码执行相关 ====================

    // 运行代码
    runCode(code, language = 'python') {
        return request.post('/programming/code/run', { code, language })
    }
}
