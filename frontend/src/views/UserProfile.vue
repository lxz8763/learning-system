<template>
  <div class="user-profile-container">
    <el-card class="profile-header" v-loading="loading">
      <div class="header-content">
        <el-avatar :src="getUserAvatar(userInfo.avatar)" :size="100" />
        <div class="user-info">
          <h2>{{ userInfo.username }}</h2>
          <p v-if="userInfo.nickname" class="nickname">{{ userInfo.nickname }}</p>
          <div class="stats">
            <div class="stat-item">
              <div class="stat-value">{{ stats.total_posts || 0 }}</div>
              <div class="stat-label">帖子</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ stats.total_comments || 0 }}</div>
              <div class="stat-label">评论</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ stats.follower_count || 0 }}</div>
              <div class="stat-label">粉丝</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ stats.following_count || 0 }}</div>
              <div class="stat-label">关注</div>
            </div>
            <div class="stat-item">
              <div class="stat-value">{{ stats.total_likes || 0 }}</div>
              <div class="stat-label">获赞</div>
            </div>
          </div>
          <el-button
            v-if="!isCurrentUser"
            :type="isFollowing ? 'default' : 'primary'"
            @click="toggleFollow"
            :loading="followLoading"
          >
            {{ isFollowing ? '已关注' : '+ 关注' }}
          </el-button>
        </div>
      </div>
    </el-card>

    <el-card class="profile-content">
      <el-tabs v-model="activeTab" @tab-change="handleTabChange">
        <el-tab-pane label="帖子" name="posts">
          <div v-if="posts.length === 0" class="empty-state">
            <el-empty description="暂无帖子" />
          </div>
          <div v-else class="posts-list">
            <div
              v-for="post in posts"
              :key="post.id"
              class="post-item"
              @click="goToPost(post.id)"
            >
              <h3>{{ post.title }}</h3>
              <p class="excerpt">{{ post.content.substring(0, 100) }}...</p>
              <div class="post-meta">
                <el-tag :type="getCategoryType(post.category)" size="small">
                  {{ getCategoryLabel(post.category) }}
                </el-tag>
                <span class="stats">
                  <el-icon><View /></el-icon> {{ post.view_count }}
                  <el-icon><ChatDotRound /></el-icon> {{ post.comment_count }}
                  <el-icon><Star /></el-icon> {{ post.like_count }}
                </span>
                <span class="time">{{ formatTime(post.created_at) }}</span>
              </div>
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane label="评论" name="comments">
          <div v-if="comments.length === 0" class="empty-state">
            <el-empty description="暂无评论" />
          </div>
          <div v-else class="comments-list">
            <div
              v-for="comment in comments"
              :key="comment.id"
              class="comment-item"
              @click="comment.post && goToPost(comment.post.id)"
            >
              <p class="comment-content">{{ comment.content }}</p>
              <div class="comment-meta">
                <span class="post-title" v-if="comment.post">回复：{{ comment.post.title }}</span>
                <span class="time">{{ formatTime(comment.created_at) }}</span>
              </div>
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane label="关注" name="following">
          <div v-if="followingList.length === 0" class="empty-state">
            <el-empty description="暂无关注" />
          </div>
          <div v-else class="user-list">
            <div
              v-for="user in followingList"
              :key="user.id"
              class="user-item"
              @click="goToProfile(user.id)"
            >
              <el-avatar :src="getUserAvatar(user.avatar)" :size="50" />
              <div class="user-info-small">
                <div class="username">{{ user.username }}</div>
                <div class="nickname">{{ user.nickname || '未设置昵称' }}</div>
              </div>
            </div>
          </div>
        </el-tab-pane>

        <el-tab-pane label="粉丝" name="followers">
          <div v-if="followersList.length === 0" class="empty-state">
            <el-empty description="暂无粉丝" />
          </div>
          <div v-else class="user-list">
            <div
              v-for="user in followersList"
              :key="user.id"
              class="user-item"
              @click="goToProfile(user.id)"
            >
              <el-avatar :src="getUserAvatar(user.avatar)" :size="50" />
              <div class="user-info-small">
                <div class="username">{{ user.username }}</div>
                <div class="nickname">{{ user.nickname || '未设置昵称' }}</div>
              </div>
            </div>
          </div>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { View, ChatDotRound, Star } from '@element-plus/icons-vue'
import { 
  getUserProfile, 
  toggleFollow as toggleFollowAPI,
  getUserComments,
  getUserFollowers,
  getUserFollowing
} from '@/api/community'
import { useUserStore } from '@/store/user'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const userId = computed(() => parseInt(route.params.id))
const isCurrentUser = computed(() => userId.value === userStore.userInfo.id)

const loading = ref(false)
const followLoading = ref(false)
const activeTab = ref('posts')

const userInfo = ref({})
const stats = ref({
  total_posts: 0,
  total_comments: 0,
  follower_count: 0,
  following_count: 0,
  total_likes: 0,
  total_favorites: 0,
  total_points: 0
})
const isFollowing = ref(false)
const posts = ref([])
const comments = ref([])
const followingList = ref([])
const followersList = ref([])

const loadUserProfile = async () => {
  loading.value = true
  try {
    const response = await getUserProfile(userId.value)
    userInfo.value = response.user
    stats.value = response.stats
    isFollowing.value = response.is_following
    posts.value = response.recent_posts || []
  } catch (error) {
    console.error('加载用户资料失败', error)
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

const toggleFollow = async () => {
  followLoading.value = true
  try {
    const response = await toggleFollowAPI(userId.value)
    isFollowing.value = response.is_following
    stats.value.follower_count += isFollowing.value ? 1 : -1
    ElMessage.success(isFollowing.value ? '关注成功' : '取消关注')
  } catch (error) {
    console.error('操作失败', error)
    ElMessage.error('操作失败')
  } finally {
    followLoading.value = false
  }
}

const handleTabChange = async (tab) => {
  console.log('切换到', tab)
  
  if (tab === 'comments' && comments.value.length === 0) {
    await loadComments()
  } else if (tab === 'following' && followingList.value.length === 0) {
    await loadFollowing()
  } else if (tab === 'followers' && followersList.value.length === 0) {
    await loadFollowers()
  }
}

const loadComments = async () => {
  try {
    const response = await getUserComments(userId.value, { page: 1, page_size: 20 })
    comments.value = response.comments || []
  } catch (error) {
    console.error('加载评论失败', error)
  }
}

const loadFollowing = async () => {
  try {
    const response = await getUserFollowing(userId.value, { page: 1, page_size: 50 })
    followingList.value = response.following || []
  } catch (error) {
    console.error('加载关注列表失败', error)
  }
}

const loadFollowers = async () => {
  try {
    const response = await getUserFollowers(userId.value, { page: 1, page_size: 50 })
    followersList.value = response.followers || []
  } catch (error) {
    console.error('加载粉丝列表失败', error)
  }
}

const goToPost = (id) => {
  router.push(`/community/${id}`)
}

const goToProfile = (id) => {
  router.push(`/community/user/${id}`)
}

const getUserAvatar = (avatar) => {
  if (!avatar) return ''
  return `http://localhost:8000${avatar}`
}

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

const getCategoryLabel = (category) => {
  const labelMap = {
    learning: '学习',
    campus: '校园',
    resource: '资源',
    qa: '问答',
    chat: '闲聊'
  }
  return labelMap[category] || category
}

const formatTime = (time) => {
  if (!time) return ''
  return new Date(time).toLocaleString('zh-CN')
}

// 重置所有数据
const resetData = () => {
  userInfo.value = {}
  stats.value = {
    total_posts: 0,
    total_comments: 0,
    follower_count: 0,
    following_count: 0,
    total_likes: 0,
    total_favorites: 0,
    total_points: 0
  }
  posts.value = []
  comments.value = []
  followingList.value = []
  followersList.value = []
  isFollowing.value = false
  activeTab.value = 'posts'
}

// 监听路由参数变化
watch(() => route.params.id, (newId, oldId) => {
  if (newId && newId !== oldId) {
    resetData()
    loadUserProfile()
  }
})

onMounted(() => {
  loadUserProfile()
})
</script>

<style scoped lang="scss">
.user-profile-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;

  .profile-header {
    margin-bottom: 20px;

    .header-content {
      display: flex;
      gap: 30px;

      .user-info {
        flex: 1;

        h2 {
          margin: 0 0 5px;
          font-size: 28px;
        }

        .nickname {
          color: #909399;
          margin: 0 0 20px;
        }

        .stats {
          display: flex;
          gap: 40px;
          margin-bottom: 20px;

          .stat-item {
            text-align: center;

            .stat-value {
              font-size: 24px;
              font-weight: bold;
              color: #409eff;
            }

            .stat-label {
              font-size: 14px;
              color: #909399;
              margin-top: 5px;
            }
          }
        }
      }
    }
  }

  .profile-content {
    .posts-list, .comments-list {
      .post-item, .comment-item {
        padding: 15px;
        border-bottom: 1px solid #eee;
        cursor: pointer;
        transition: all 0.3s;

        &:hover {
          background: #f5f7fa;
        }

        &:last-child {
          border-bottom: none;
        }

        h3 {
          margin: 0 0 10px;
          font-size: 16px;
        }

        .excerpt, .comment-content {
          color: #606266;
          line-height: 1.6;
          margin: 0 0 10px;
        }

        .post-meta, .comment-meta {
          display: flex;
          align-items: center;
          gap: 15px;
          font-size: 13px;
          color: #909399;

          .stats {
            display: flex;
            align-items: center;
            gap: 10px;

            .el-icon {
              margin-right: 3px;
            }
          }
        }
      }
    }

    .user-list {
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
      gap: 15px;

      .user-item {
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 15px;
        border: 1px solid #eee;
        border-radius: 8px;
        cursor: pointer;
        transition: all 0.3s;

        &:hover {
          border-color: #409eff;
          box-shadow: 0 2px 12px rgba(64, 158, 255, 0.2);
        }

        .user-info-small {
          flex: 1;

          .username {
            font-weight: 500;
            color: #303133;
          }

          .nickname {
            font-size: 12px;
            color: #909399;
            margin-top: 3px;
          }
        }
      }
    }

    .empty-state {
      padding: 40px 0;
    }
  }
}
</style>
