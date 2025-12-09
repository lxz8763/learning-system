import request from './request'

// 获取游戏列表
export const getGames = (category) => {
    return request.get('/games/games', { params: { category } })
}

// 获取游戏详情
export const getGame = (gameId) => {
    return request.get(`/games/games/${gameId}`)
}

// 提交游戏记录
export const submitGameRecord = (gameId, data) => {
    return request.post(`/games/games/${gameId}/records`, data)
}

// 获取我的游戏记录
export const getMyRecords = (params) => {
    return request.get('/games/records', { params })
}

// 获取我的游戏统计
export const getMyStats = () => {
    return request.get('/games/stats')
}

// 获取游戏仪表板
export const getDashboard = () => {
    return request.get('/games/dashboard')
}

// 获取所有成就
export const getAchievements = () => {
    return request.get('/games/achievements')
}

// 获取我的成就
export const getMyAchievements = () => {
    return request.get('/games/my-achievements')
}

// 获取排行榜
export const getLeaderboard = (gameId, limit = 10) => {
    return request.get(`/games/leaderboard/${gameId}`, { params: { limit } })
}
