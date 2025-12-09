import request from './request'

// 上传图片
export const uploadImage = (file) => {
    const formData = new FormData()
    formData.append('file', file)
    return request({
        url: '/community/upload-image',
        method: 'post',
        data: formData,
        headers: {
            'Content-Type': 'multipart/form-data'
        }
    })
}

// 获取帖子列表
export const getPosts = (params) => {
    return request({
        url: '/community/posts',
        method: 'get',
        params
    })
}

// 获取帖子详情
export const getPost = (id) => {
    return request({
        url: `/community/posts/${id}`,
        method: 'get'
    })
}

// 创建帖子
export const createPost = (data) => {
    return request({
        url: '/community/posts',
        method: 'post',
        data
    })
}

// 更新帖子
export const updatePost = (id, data) => {
    return request({
        url: `/community/posts/${id}`,
        method: 'put',
        data
    })
}

// 删除帖子
export const deletePost = (id) => {
    return request({
        url: `/community/posts/${id}`,
        method: 'delete'
    })
}

// 点赞/取消点赞帖子
export const toggleLike = (id) => {
    return request({
        url: `/community/posts/${id}/like`,
        method: 'post'
    })
}

// 收藏/取消收藏帖子
export const toggleFavorite = (id) => {
    return request({
        url: `/community/posts/${id}/favorite`,
        method: 'post'
    })
}

// 获取帖子评论列表
export const getComments = (postId) => {
    return request({
        url: `/community/posts/${postId}/comments`,
        method: 'get'
    })
}

// 创建评论
export const createComment = (postId, data) => {
    return request({
        url: `/community/posts/${postId}/comments`,
        method: 'post',
        data
    })
}

// 获取用户社区资料
export const getUserProfile = (userId) => {
    return request({
        url: `/community/users/${userId}/profile`,
        method: 'get'
    })
}

// 关注/取消关注用户
export const toggleFollow = (userId) => {
    return request({
        url: `/community/users/${userId}/follow`,
        method: 'post'
    })
}

// 获取用户评论列表
export const getUserComments = (userId, params) => {
    return request({
        url: `/community/users/${userId}/comments`,
        method: 'get',
        params
    })
}

// 获取用户粉丝列表
export const getUserFollowers = (userId, params) => {
    return request({
        url: `/community/users/${userId}/followers`,
        method: 'get',
        params
    })
}

// 获取用户关注列表
export const getUserFollowing = (userId, params) => {
    return request({
        url: `/community/users/${userId}/following`,
        method: 'get',
        params
    })
}

// 获取分类统计
export const getCategoryStats = () => {
    return request({
        url: '/community/stats/categories',
        method: 'get'
    })
}

// 获取热门话题
export const getHotTopics = () => {
    return request({
        url: '/community/stats/hot-topics',
        method: 'get'
    })
}

// 搜索用户（用于@提及）
export const searchUsers = (keyword) => {
    return request({
        url: '/community/search-users',
        method: 'get',
        params: { keyword }
    })
}

// 获取通知列表
export const getNotifications = (params) => {
    return request({
        url: '/community/notifications',
        method: 'get',
        params
    })
}

// 标记通知已读
export const markNotificationRead = (id) => {
    return request({
        url: `/community/notifications/${id}/read`,
        method: 'put'
    })
}

// 标记全部已读
export const markAllRead = () => {
    return request({
        url: '/community/notifications/read-all',
        method: 'put'
    })
}

// ========== 管理端API ==========

// 获取管理统计
export const getAdminStats = () => {
    return request({
        url: '/admin/community/stats',
        method: 'get'
    })
}

// 获取管理端帖子列表
export const getAdminPosts = (params) => {
    return request({
        url: '/admin/community/posts',
        method: 'get',
        params
    })
}

// 置顶/取消置顶帖子
export const togglePinPost = (id) => {
    return request({
        url: `/admin/community/posts/${id}/pin`,
        method: 'put'
    })
}

// 加精/取消精华帖子
export const toggleEssencePost = (id) => {
    return request({
        url: `/admin/community/posts/${id}/essence`,
        method: 'put'
    })
}

// 管理员删除帖子
export const adminDeletePost = (id, permanent = false) => {
    return request({
        url: `/admin/community/posts/${id}`,
        method: 'delete',
        params: { permanent }
    })
}

// 恢复已删除的帖子
export const restorePost = (id) => {
    return request({
        url: `/admin/community/posts/${id}/restore`,
        method: 'put'
    })
}

// 审核通过
export const approvePost = (id) => {
    return request({
        url: `/admin/community/posts/${id}/approve`,
        method: 'put'
    })
}

// 审核拒绝
export const rejectPost = (id) => {
    return request({
        url: `/admin/community/posts/${id}/reject`,
        method: 'put'
    })
}

// 获取管理端评论列表
export const getAdminComments = (params) => {
    return request({
        url: '/admin/community/comments',
        method: 'get',
        params
    })
}

// 管理员删除评论
export const adminDeleteComment = (id, permanent = false) => {
    return request({
        url: `/admin/community/comments/${id}`,
        method: 'delete',
        params: { permanent }
    })
}

// 获取活跃用户
export const getActiveUsers = (params) => {
    return request({
        url: '/admin/community/users/active',
        method: 'get',
        params
    })
}

// 获取用户社区统计
export const getUserCommunityStats = (userId) => {
    return request({
        url: `/admin/community/users/${userId}/stats`,
        method: 'get'
    })
}

// 获取趋势数据
export const getTrends = (params) => {
    return request({
        url: '/admin/community/analytics/trends',
        method: 'get',
        params
    })
}
