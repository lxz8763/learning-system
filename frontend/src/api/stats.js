import request from './request'

export const statsApi = {
    // 获取学习概览
    async getOverview() {
        return await request.get('/stats/overview')
    },

    // 获取周统计数据
    async getWeeklyStats() {
        return await request.get('/stats/weekly')
    },

    // 获取月统计数据
    async getMonthlyStats(year, month) {
        return await request.get('/stats/monthly', { params: { year, month } })
    },

    // 获取单词掌握度分布
    async getWordMastery() {
        return await request.get('/stats/word-mastery')
    },

    // 获取单词学习统计（直接从words API）
    async getWordStats() {
        return await request.get('/words/stats')
    },

    // 获取各模块统计数据
    async getModuleStats() {
        return await request.get('/stats/modules')
    }
}
