<template>
  <div class="post-detail-container" v-loading="loading">
    <div v-if="post" class="detail-wrapper">
      <!-- 返回按钮 -->
      <el-button :icon="ArrowLeft" @click="goBack" class="back-btn">
        返回列表
      </el-button>

      <!-- 帖子详情 -->
      <div class="post-detail">
        <!-- 标题区域 -->
        <div class="post-header">
          <div class="title-tags">
            <el-tag v-if="post.is_pinned" type="warning" size="small">📌 置顶</el-tag>
            <el-tag v-if="post.is_essence" type="success" size="small">⭐ 精华</el-tag>
            <el-tag :type="getCategoryType(post.category)" size="small">
              {{ getCategoryLabel(post.category) }}
            </el-tag>
          </div>
          <h1 class="post-title">{{ post.title }}</h1>
          
          <!-- 作者信息 -->
          <div class="author-info">
            <el-avatar 
              :src="getUserAvatar(post.user?.avatar)" 
              :size="50"
              style="cursor: pointer;"
              @click="router.push(`/community/user/${post.user?.id}`)"
            />
            <div class="author-details">
              <div 
                class="author-name"
                style="cursor: pointer;"
                @click="router.push(`/community/user/${post.user?.id}`)"
              >{{ post.user?.username || '匿名用户' }}</div>
              <div class="post-time">{{ formatFullTime(post.created_at) }}</div>
            </div>
            <el-button
              v-if="!isAuthor"
              :type="post.is_following ? 'info' : 'primary'"
              size="small"
              @click="handleFollow"
            >
              {{ post.is_following ? '已关注' : '+ 关注' }}
            </el-button>
          </div>
        </div>

        <!-- 帖子内容 -->
        <div class="post-content">
          <div class="content-text">{{ post.content }}</div>
          
          <!-- 图片展示 -->
          <div v-if="post.images" class="post-images">
            <el-image
              v-for="(img, index) in parseImages(post.images)"
              :key="index"
              :src="img"
              :preview-src-list="parseImages(post.images)"
              :initial-index="index"
              fit="cover"
              class="post-image"
            />
          </div>
          
          <!-- 标签 -->
          <div v-if="post.tags" class="post-tags">
            <el-tag
              v-for="tag in post.tags.split(',')"
              :key="tag"
              type="info"
              effect="plain"
            >
              #{{ tag }}
            </el-tag>
          </div>
        </div>

        <!-- 互动按钮 -->
        <div class="post-actions">
          <div class="action-stats">
            <span class="stat-item">
              <el-icon><View /></el-icon>
              {{ post.view_count }} 浏览
            </span>
          </div>
          
          <div class="action-buttons">
            <el-button
              :class="{ liked: post.is_liked }"
              @click="handleLike"
            >
              <el-icon><Star /></el-icon>
              点赞 ({{ post.like_count }})
            </el-button>
            <el-button
              :class="{ favorited: post.is_favorited }"
              @click="handleFavorite"
            >
              <el-icon><Collection /></el-icon>
              收藏
            </el-button>
            <el-button @click="showCommentInput = true">
              <el-icon><ChatDotRound /></el-icon>
              评论 ({{ post.comment_count }})
            </el-button>
            <el-button
              v-if="isAuthor"
              type="warning"
              @click="showEditDialog = true"
            >
              <el-icon><Edit /></el-icon>
              编辑
            </el-button>
            <el-button
              v-if="isAuthor"
              type="danger"
              @click="handleDelete"
            >
              <el-icon><Delete /></el-icon>
              删除
            </el-button>
          </div>
        </div>
      </div>

      <!-- 评论区 -->
      <div class="comments-section">
        <h2 class="section-title">💬 评论 ({{ comments.length }})</h2>
        
        <!-- 发表评论 -->
        <div class="comment-input" v-if="showCommentInput">
          <el-input
            v-model="commentContent"
            type="textarea"
            :rows="4"
            placeholder="发表你的看法..."
            maxlength="1000"
            show-word-limit
          />
          <div class="input-actions">
            <el-button @click="showCommentInput = false">取消</el-button>
            <el-button
              type="primary"
              @click="submitComment"
              :loading="submittingComment"
            >
              发表评论
            </el-button>
          </div>
        </div>

        <!-- 评论列表 -->
        <div class="comments-list">
          <div
            v-for="comment in comments"
            :key="comment.id"
            class="comment-item"
          >
            <el-avatar 
              :src="getUserAvatar(comment.user?.avatar)" 
              :size="40"
              style="cursor: pointer;"
              @click="router.push(`/community/user/${comment.user?.id}`)"
            />
            <div class="comment-content">
              <div class="comment-header">
                <span 
                  class="author-name"
                  style="cursor: pointer;"
                  @click="router.push(`/community/user/${comment.user?.id}`)"
                >{{ comment.user?.username || '匿名用户' }}</span>
                <span class="comment-time">{{ formatTime(comment.created_at) }}</span>
              </div>
              <div class="comment-text">{{ comment.content }}</div>
              <div class="comment-actions">
                <el-button text size="small" @click="replyTo(comment)">
                  <el-icon><ChatLineRound /></el-icon>
                  回复
                </el-button>
              </div>

              <!-- 子评论 -->
              <div v-if="comment.replies && comment.replies.length > 0" class="replies">
                <div
                  v-for="reply in comment.replies"
                  :key="reply.id"
                  class="reply-item"
                >
                  <el-avatar :src="getUserAvatar(reply.user?.avatar)" :size="32" />
                  <div class="reply-content">
                    <div class="reply-header">
                      <span class="author-name">{{ reply.user?.username || '匿名用户' }}</span>
                      <span class="reply-time">{{ formatTime(reply.created_at) }}</span>
                    </div>
                    <div class="reply-text">{{ reply.content }}</div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div v-if="comments.length === 0" class="empty-comments">
          <el-empty description="暂无评论，快来抢沙发吧！" />
        </div>
      </div>
    </div>

    <!-- 编辑对话框 -->
    <el-dialog
      v-model="showEditDialog"
      title="编辑帖子"
      width="700px"
    >
      <el-form :model="editForm" ref="editFormRef" label-width="80px">
        <el-form-item label="标题" prop="title">
          <el-input v-model="editForm.title" maxlength="200" show-word-limit />
        </el-form-item>
        <el-form-item label="分类" prop="category">
          <el-select v-model="editForm.category">
            <el-option label="📚 学习交流" value="learning" />
            <el-option label="🏫 校园生活" value="campus" />
            <el-option label="📖 资源分享" value="resource" />
            <el-option label="❓ 问答求助" value="qa" />
            <el-option label="💭 随便聊聊" value="chat" />
          </el-select>
        </el-form-item>
        <el-form-item label="标签" prop="tags">
          <el-input v-model="editForm.tags" />
        </el-form-item>
        <el-form-item label="内容" prop="content">
          <el-input v-model="editForm.content" type="textarea" :rows="10" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="showEditDialog = false">取消</el-button>
        <el-button type="primary" @click="submitEdit" :loading="submitting">
          保存
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  ArrowLeft, View, Star, Collection, ChatDotRound, Edit, Delete, ChatLineRound
} from '@element-plus/icons-vue'
import {
  getPost, updatePost, deletePost, toggleLike, toggleFavorite,
  getComments, createComment, toggleFollow
} from '@/api/community'
import { useUserStore } from '@/store/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const post = ref(null)
const comments = ref([])
const loading = ref(false)
const submitting = ref(false)
const submittingComment = ref(false)
const showCommentInput = ref(false)
const showEditDialog = ref(false)
const commentContent = ref('')
const replyToComment = ref(null)

const editFormRef = ref(null)
const editForm = ref({
  title: '',
  content: '',
  category: '',
  tags: ''
})

const isAuthor = computed(() => {
  return post.value && userStore.userInfo && post.value.user?.id === userStore.userInfo.id
})

// 加载帖子详情
const loadPost = async () => {
  loading.value = true
  try {
    const data = await getPost(route.params.id)
    post.value = data
    
    // 初始化编辑表单
    editForm.value = {
      title: data.title,
      content: data.content,
      category: data.category,
      tags: data.tags || ''
    }
  } catch (error) {
    ElMessage.error('加载帖子失败')
    router.push('/community')
  } finally {
    loading.value = false
  }
}

// 加载评论
const loadComments = async () => {
  try {
    const data = await getComments(route.params.id)
    comments.value = data
  } catch (error) {
    console.error('加载评论失败', error)
  }
}

// 点赞
const handleLike = async () => {
  try {
    const data = await toggleLike(post.value.id)
    post.value.is_liked = data.is_liked
    post.value.like_count = data.like_count
    ElMessage.success(data.is_liked ? '点赞成功' : '取消点赞')
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

// 收藏
const handleFavorite = async () => {
  try {
    const data = await toggleFavorite(post.value.id)
    post.value.is_favorited = data.is_favorited
    ElMessage.success(data.is_favorited ? '收藏成功' : '取消收藏')
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

// 关注
const handleFollow = async () => {
  try {
    const data = await toggleFollow(post.value.user.id)
    post.value.is_following = data.is_following
    ElMessage.success(data.is_following ? '关注成功' : '取消关注')
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

// 提交评论
const submitComment = async () => {
  if (!commentContent.value.trim()) {
    ElMessage.warning('请输入评论内容')
    return
  }
  
  submittingComment.value = true
  try {
    await createComment(post.value.id, {
      content: commentContent.value,
      parent_id: replyToComment.value?.id
    })
    ElMessage.success('评论成功！获得5积分')
    commentContent.value = ''
    replyToComment.value = null
    showCommentInput.value = false
    post.value.comment_count++
    await loadComments()
  } catch (error) {
    ElMessage.error('评论失败')
  } finally {
    submittingComment.value = false
  }
}

// 回复评论
const replyTo = (comment) => {
  replyToComment.value = comment
  showCommentInput.value = true
  commentContent.value = `@${comment.user?.username || '用户'} `
}

// 提交编辑
const submitEdit = async () => {
  submitting.value = true
  try {
    await updatePost(post.value.id, editForm.value)
    ElMessage.success('更新成功')
    showEditDialog.value = false
    await loadPost()
  } catch (error) {
    ElMessage.error('更新失败')
  } finally {
    submitting.value = false
  }
}

// 删除帖子
const handleDelete = async () => {
  try {
    await ElMessageBox.confirm('确定要删除这篇帖子吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await deletePost(post.value.id)
    ElMessage.success('删除成功')
    router.push('/community')
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 返回
const goBack = () => {
  router.push('/community')
}

// 获取头像URL
const getUserAvatar = (avatar) => {
  if (!avatar) return ''
  return `http://localhost:8000${avatar}`
}

// 解析图片
const parseImages = (imagesStr) => {
  if (!imagesStr) return []
  try {
    const images = JSON.parse(imagesStr)
    return images.map(img => {
      if (img.startsWith('http')) return img
      return `http://localhost:8000${img}`
    })
  } catch {
    return []
  }
}

// 获取分类类型
const getCategoryType = (category) => {
  const typeMap = {
    learning: 'primary',
    campus: 'success',
    resource: 'warning',
    qa: 'danger',
    chat: 'info'
  }
  return typeMap[category] || 'info'
}

// 获取分类标签
const getCategoryLabel = (category) => {
  const labelMap = {
    learning: '学习交流',
    campus: '校园生活',
    resource: '资源分享',
    qa: '问答求助',
    chat: '随便聊聊'
  }
  return labelMap[category] || category
}

// 格式化时间
const formatTime = (time) => {
  const now = new Date()
  const postTime = new Date(time)
  const diff = now - postTime
  
  const minute = 60 * 1000
  const hour = 60 * minute
  const day = 24 * hour
  
  if (diff < minute) {
    return '刚刚'
  } else if (diff < hour) {
    return `${Math.floor(diff / minute)}分钟前`
  } else if (diff < day) {
    return `${Math.floor(diff / hour)}小时前`
  } else if (diff < 7 * day) {
    return `${Math.floor(diff / day)}天前`
  } else {
    return postTime.toLocaleDateString()
  }
}

const formatFullTime = (time) => {
  return new Date(time).toLocaleString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit',
    hour: '2-digit',
    minute: '2-digit'
  })
}

onMounted(() => {
  loadPost()
  loadComments()
})
</script>

<style scoped lang="scss">
.post-detail-container {
  max-width: 900px;
  margin: 0 auto;
  padding: 20px;
}

.back-btn {
  margin-bottom: 20px;
}

.post-detail {
  background: white;
  padding: 40px;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  margin-bottom: 30px;
}

.post-header {
  border-bottom: 1px solid #f0f0f0;
  padding-bottom: 20px;
  margin-bottom: 30px;
  
  .title-tags {
    display: flex;
    gap: 10px;
    margin-bottom: 15px;
  }
  
  .post-title {
    font-size: 28px;
    font-weight: 700;
    color: #303133;
    margin: 0 0 20px;
    line-height: 1.4;
  }
  
  .author-info {
    display: flex;
    align-items: center;
    gap: 15px;
    
    .author-details {
      flex: 1;
      
      .author-name {
        font-size: 16px;
        font-weight: 600;
        color: #303133;
        margin-bottom: 5px;
      }
      
      .post-time {
        font-size: 13px;
        color: #909399;
      }
    }
  }
}

.post-content {
  margin-bottom: 30px;
  
  .content-text {
    font-size: 16px;
    line-height: 1.8;
    color: #303133;
    white-space: pre-wrap;
    margin-bottom: 20px;
  }
  
  .post-images {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
    gap: 10px;
    margin-bottom: 20px;

    .post-image {
      width: 100%;
      height: 200px;
      border-radius: 8px;
      cursor: pointer;
    }
  }
  
  .post-tags {
    display: flex;
    gap: 10px;
    flex-wrap: wrap;
  }
}

.post-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding-top: 20px;
  border-top: 1px solid #f0f0f0;
  
  .action-stats {
    color: #909399;
    font-size: 14px;
    
    .stat-item {
      display: inline-flex;
      align-items: center;
      gap: 5px;
      margin-right: 20px;
    }
  }
  
  .action-buttons {
    display: flex;
    gap: 10px;
    
    .liked {
      color: #f56c6c;
      border-color: #f56c6c;
    }
    
    .favorited {
      color: #e6a23c;
      border-color: #e6a23c;
    }
  }
}

.comments-section {
  background: white;
  padding: 30px;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  
  .section-title {
    font-size: 20px;
    font-weight: 600;
    margin: 0 0 20px;
    color: #303133;
  }
}

.comment-input {
  margin-bottom: 30px;
  
  .input-actions {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
    margin-top: 10px;
  }
}

.comments-list {
  .comment-item {
    display: flex;
    gap: 15px;
    padding: 20px 0;
    border-bottom: 1px solid #f0f0f0;
    
    &:last-child {
      border-bottom: none;
    }
    
    .comment-content {
      flex: 1;
      
      .comment-header {
        display: flex;
        justify-content: space-between;
        margin-bottom: 10px;
        
        .author-name {
          font-weight: 600;
          color: #303133;
        }
        
        .comment-time {
          font-size: 13px;
          color: #909399;
        }
      }
      
      .comment-text {
        font-size: 15px;
        line-height: 1.6;
        color: #606266;
        margin-bottom: 10px;
      }
      
      .comment-actions {
        font-size: 13px;
      }
    }
  }
}

.replies {
  margin-top: 15px;
  padding-left: 20px;
  border-left: 2px solid #f0f0f0;
  
  .reply-item {
    display: flex;
    gap: 10px;
    margin-bottom: 15px;
    
    &:last-child {
      margin-bottom: 0;
    }
    
    .reply-content {
      flex: 1;
      
      .reply-header {
        display: flex;
        justify-content: space-between;
        margin-bottom: 5px;
        
        .author-name {
          font-size: 14px;
          font-weight: 600;
          color: #303133;
        }
        
        .reply-time {
          font-size: 12px;
          color: #909399;
        }
      }
      
      .reply-text {
        font-size: 14px;
        line-height: 1.6;
        color: #606266;
      }
    }
  }
}

.empty-comments {
  padding: 40px 0;
}
</style>
