import request from './request'

// ==================== 听力学习 ====================

/**
 * 获取听力材料列表
 */
export function getListeningMaterials(params = {}) {
  return request({
    url: '/english/listening/materials',
    method: 'get',
    params
  })
}

/**
 * 获取听力材料详情
 */
export function getListeningMaterial(id) {
  return request({
    url: `/english/listening/materials/${id}`,
    method: 'get'
  })
}

/**
 * 创建听力材料
 */
export function createListeningMaterial(data) {
  return request({
    url: '/english/listening/materials',
    method: 'post',
    data
  })
}

// ==================== 阅读学习 ====================

/**
 * 获取阅读文章列表
 */
export function getReadingArticles(params = {}) {
  return request({
    url: '/english/reading/articles',
    method: 'get',
    params
  })
}

/**
 * 获取阅读文章详情
 */
export function getReadingArticle(id) {
  return request({
    url: `/english/reading/articles/${id}`,
    method: 'get'
  })
}

/**
 * 创建阅读文章
 */
export function createReadingArticle(data) {
  return request({
    url: '/english/reading/articles',
    method: 'post',
    data
  })
}

// ==================== 口语学习 ====================

/**
 * 获取口语场景列表
 */
export function getSpeakingScenarios(params = {}) {
  return request({
    url: '/english/speaking/scenarios',
    method: 'get',
    params
  })
}

/**
 * 获取口语场景详情
 */
export function getSpeakingScenario(id) {
  return request({
    url: `/english/speaking/scenarios/${id}`,
    method: 'get'
  })
}

/**
 * 创建口语场景
 */
export function createSpeakingScenario(data) {
  return request({
    url: '/english/speaking/scenarios',
    method: 'post',
    data
  })
}

/**
 * 获取跟读句子列表
 */
export function getSpeakingSentences(params = {}) {
  return request({
    url: '/english/speaking/sentences',
    method: 'get',
    params
  })
}

/**
 * 创建跟读句子
 */
export function createSpeakingSentence(data) {
  return request({
    url: '/english/speaking/sentences',
    method: 'post',
    data
  })
}

// ==================== 练习记录 ====================

/**
 * 保存练习记录
 */
export function savePracticeRecord(data) {
  return request({
    url: '/english/practice/record',
    method: 'post',
    data
  })
}

/**
 * 获取练习记录
 */
export function getPracticeRecords(params = {}) {
  return request({
    url: '/english/practice/records',
    method: 'get',
    params
  })
}

// ==================== 生词本 ====================

/**
 * 添加生词
 */
export function addWordNote(data) {
  return request({
    url: '/english/word-notes',
    method: 'post',
    data
  })
}

/**
 * 获取生词列表
 */
export function getWordNotes(params = {}) {
  return request({
    url: '/english/word-notes',
    method: 'get',
    params
  })
}

/**
 * 删除生词
 */
export function deleteWordNote(id) {
  return request({
    url: `/english/word-notes/${id}`,
    method: 'delete'
  })
}

// ==================== 语音评分 ====================

/**
 * AI语音评分
 * @param {Object} data - { text: 目标文本, user_text: 用户说的文本, audio_base64: 音频数据 }
 */
export function assessSpeech(data) {
  return request({
    url: '/english/speaking/assess',
    method: 'post',
    data
  })
}

export default {
  // 听力
  getListeningMaterials,
  getListeningMaterial,
  createListeningMaterial,
  // 阅读
  getReadingArticles,
  getReadingArticle,
  createReadingArticle,
  // 口语
  getSpeakingScenarios,
  getSpeakingScenario,
  createSpeakingScenario,
  getSpeakingSentences,
  createSpeakingSentence,
  // 练习记录
  savePracticeRecord,
  getPracticeRecords,
  // 生词本
  addWordNote,
  getWordNotes,
  deleteWordNote,
  // 语音评分
  assessSpeech
}
