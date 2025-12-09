import request from './request'

export const aiApi = {
    // ============ 顾问角色 ============
    // 获取所有顾问
    getAdvisors(category = '') {
        return request.get('/ai/advisors', { params: { category } })
    },

    // 获取单个顾问详情
    getAdvisor(advisorId) {
        return request.get(`/ai/advisors/${advisorId}`)
    },

    // ============ 会话管理 ============
    // 获取会话列表
    getConversations(params = {}) {
        return request.get('/ai/conversations', { params })
    },

    // 创建新会话
    createConversation(advisorId, title = '') {
        return request.post('/ai/conversations', {
            advisor_id: advisorId,
            title
        })
    },

    // 获取会话详情
    getConversation(conversationId) {
        return request.get(`/ai/conversations/${conversationId}`)
    },

    // 删除会话
    deleteConversation(conversationId) {
        return request.delete(`/ai/conversations/${conversationId}`)
    },

    // 置顶/取消置顶会话
    togglePinConversation(conversationId) {
        return request.put(`/ai/conversations/${conversationId}/pin`)
    },

    // 更新会话标题
    updateConversationTitle(conversationId, title) {
        return request.put(`/ai/conversations/${conversationId}/title`, null, {
            params: { title }
        })
    },

    // ============ 消息 ============
    // 获取会话消息
    getMessages(conversationId, page = 1, pageSize = 50) {
        return request.get(`/ai/conversations/${conversationId}/messages`, {
            params: { page, page_size: pageSize }
        })
    },

    // 发送消息（非流式）
    sendMessage(conversationId, message) {
        return request.post('/ai/chat', {
            conversation_id: conversationId,
            message
        })
    },

    // 发送消息（流式）- 返回 EventSource URL
    getChatStreamUrl() {
        return '/api/ai/chat/stream'
    },

    // ============ 使用统计 ============
    // 获取使用统计
    getUsageStats() {
        return request.get('/ai/usage')
    }
}

// 流式聊天辅助函数
export async function streamChat(conversationId, message, onChunk, onComplete, onError, onTitleUpdate, onUserMessageId, onAssistantMessageId) {
    const token = localStorage.getItem('token')

    try {
        const response = await fetch('/api/ai/chat/stream', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${token}`
            },
            body: JSON.stringify({
                conversation_id: conversationId,
                message
            })
        })

        if (!response.ok) {
            const error = await response.json()
            throw new Error(error.detail || '请求失败')
        }

        const reader = response.body.getReader()
        const decoder = new TextDecoder()
        let buffer = ''

        while (true) {
            const { done, value } = await reader.read()

            if (done) {
                break
            }

            buffer += decoder.decode(value, { stream: true })
            const lines = buffer.split('\n\n')
            // 保留最后一个可能不完整的片段
            buffer = lines.pop() || ''

            for (const line of lines) {
                if (line.trim() === '') continue
                if (line.startsWith('data: ')) {
                    try {
                        const data = JSON.parse(line.slice(6))

                        if (data.error) {
                            onError && onError(data.error)
                            return
                        }

                        // 处理用户消息ID
                        if (data.userMessageId) {
                            onUserMessageId && onUserMessageId(data.userMessageId)
                        }

                        // 处理AI消息ID
                        if (data.assistantMessageId) {
                            onAssistantMessageId && onAssistantMessageId(data.assistantMessageId)
                        }

                        if (data.done) {
                            onComplete && onComplete()
                            return
                        }

                        if (data.content) {
                            onChunk && onChunk(data.content)
                        }

                        // 处理标题更新
                        if (data.titleUpdate) {
                            onTitleUpdate && onTitleUpdate(data.titleUpdate)
                        }
                    } catch (e) {
                        console.error('解析响应失败:', e)
                    }
                }
            }
        }

        onComplete && onComplete()
    } catch (error) {
        onError && onError(error.message)
    }
}
