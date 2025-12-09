import request from './request'

export const wordApi = {
    // 获取词库列表
    getBooks() {
        return request.get('/words/books')
    },

    // 获取单词列表
    getWords(params) {
        return request.get('/words/', { params })
    },

    // 搜索单词
    searchWords(keyword) {
        return request.get('/words/', { params: { search: keyword } })
    },

    // 获取单个单词详情
    getWord(wordId) {
        return request.get(`/words/${wordId}`)
    },

    // 获取今日复习单词
    getTodayReviewWords(limit = 20) {
        return request.get('/words/today-review', { params: { limit } })
    },

    // 获取新单词（未学习过的）
    getNewWords(bookId, count = 10) {
        return request.get('/words/new-words', { params: { book_id: bookId, count } })
    },

    // 随机获取单词
    getRandomWords(bookId, count = 10) {
        return request.get('/words/random', { params: { book_id: bookId, count } })
    },

    // 开始学习新单词
    learnWord(wordId) {
        return request.post('/words/learn', null, { params: { word_id: wordId } })
    },

    // 复习单词
    reviewWord(wordId, quality) {
        return request.post('/words/review', { word_id: wordId, quality })
    },

    // 获取学习统计
    getWordStats() {
        return request.get('/words/stats')
    },

    // 获取错词本
    getWrongWords() {
        return request.get('/words/wrong-words')
    }
}
