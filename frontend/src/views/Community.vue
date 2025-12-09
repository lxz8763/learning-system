<template>
  <div class="community-container">
    <!-- 顶部区域 -->
    <div class="community-header">
      <div class="header-left">
        <h1>💬 学习社区</h1>
        <p class="subtitle">分享学习心得，交流校园生活</p>
      </div>
      <div class="header-right">
        <el-button type="primary" @click="showCreateDialog = true" :icon="Edit">
          发布帖子
        </el-button>
      </div>
    </div>

    <!-- 热门话题 -->
    <div class="hot-topics" v-if="hotTopics.length > 0">
      <span class="topic-label">🔥 热门话题：</span>
      <el-tag
        v-for="topic in hotTopics"
        :key="topic.tag"
        class="topic-tag"
        @click="searchByTag(topic.tag)"
        type="danger"
        effect="plain"
      >
        #{{ topic.tag }} ({{ topic.count }})
      </el-tag>
    </div>

    <!-- 分类和筛选 -->
    <div class="filter-section">
      <el-tabs v-model="activeCategory" @tab-change="handleCategoryChange">
        <el-tab-pane label="全部" name="all"></el-tab-pane>
        <el-tab-pane label="📚 学习交流" name="learning"></el-tab-pane>
        <el-tab-pane label="🏫 校园生活" name="campus"></el-tab-pane>
        <el-tab-pane label="📖 资源分享" name="resource"></el-tab-pane>
        <el-tab-pane label="❓ 问答求助" name="qa"></el-tab-pane>
        <el-tab-pane label="💭 随便聊聊" name="chat"></el-tab-pane>
      </el-tabs>

      <div class="filter-tools">
        <el-input
          v-model="keyword"
          placeholder="搜索帖子..."
          :prefix-icon="Search"
          @input="handleSearch"
          clearable
          style="width: 300px; margin-right: 15px;"
        />
        <el-radio-group v-model="sortBy" @change="loadPosts">
          <el-radio-button label="latest">最新</el-radio-button>
          <el-radio-button label="hot">最热</el-radio-button>
          <el-radio-button label="essence">精华</el-radio-button>
        </el-radio-group>
      </div>
    </div>

    <!-- 帖子列表 -->
    <div class="posts-list" v-loading="loading">
      <div v-if="posts.length === 0" class="empty-state">
        <el-empty description="暂无帖子，快来发布第一篇吧！" />
      </div>
      
      <div
        v-for="post in posts"
        :key="post.id"
        class="post-item"
        @click="goToDetail(post.id)"
      >
        <!-- 置顶标签 -->
        <el-tag v-if="post.is_pinned" class="pin-tag" type="warning" size="small">
          📌 置顶
        </el-tag>
        
        <!-- 精华标签 -->
        <el-tag v-if="post.is_essence" class="essence-tag" type="success" size="small">
          ⭐ 精华
        </el-tag>

        <div class="post-content">
          <h3 class="post-title">{{ post.title }}</h3>
          <p class="post-excerpt">{{ post.content.substring(0, 150) }}...</p>
          
          <!-- 图片缩略图 -->
          <div v-if="post.images" class="post-images">
            <img
              v-for="(img, index) in parseImages(post.images).slice(0, 3)"
              :key="index"
              :src="img"
              class="thumbnail"
              @click.stop="() => {}"
            />
            <div v-if="parseImages(post.images).length > 3" class="more-images">
              +{{ parseImages(post.images).length - 3 }}
            </div>
          </div>
          
          <div class="post-meta">
            <div class="meta-left">
              <el-avatar 
                :src="getUserAvatar(post.user?.avatar)" 
                :size="24" 
                style="cursor: pointer;"
                @click.stop="() => router.push(`/community/user/${post.user?.id}`)"
              />
              <span 
                class="author-name" 
                style="cursor: pointer;"
                @click.stop="() => router.push(`/community/user/${post.user?.id}`)"
              >{{ post.user?.username || '匿名用户' }}</span>
              <el-tag :type="getCategoryType(post.category)" size="small">
                {{ getCategoryLabel(post.category) }}
              </el-tag>
              <span v-if="post.tags" class="tags">
                <el-tag
                  v-for="tag in post.tags.split(',')"
                  :key="tag"
                  size="small"
                  type="info"
                  effect="plain"
                  class="tag-item"
                >
                  #{{ tag }}
                </el-tag>
              </span>
            </div>
            <div class="meta-right">
              <span class="stat-item">
                <el-icon><View /></el-icon>
                {{ post.view_count }}
              </span>
              <span class="stat-item">
                <el-icon><ChatDotRound /></el-icon>
                {{ post.comment_count }}
              </span>
              <span class="stat-item">
                <el-icon :class="{ liked: post.is_liked }">
                  <el-icon><Star /></el-icon>
                </el-icon>
                {{ post.like_count }}
              </span>
              <span class="time">{{ formatTime(post.created_at) }}</span>
            </div>
          </div>
        </div>
      </div>
    </div>

    <!-- 分页 -->
    <div class="pagination" v-if="total > pageSize">
      <el-pagination
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :total="total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next, jumper"
        @current-change="loadPosts"
        @size-change="loadPosts"
      />
    </div>

    <!-- 发布帖子对话框 -->
    <el-dialog
      v-model="showCreateDialog"
      title="发布帖子"
      width="800px"
      @close="resetForm"
    >
      <PostEditor @success="handlePostSuccess" @cancel="showCreateDialog = false" />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Edit, Search, View, ChatDotRound, Star } from '@element-plus/icons-vue'
import { getPosts, getHotTopics } from '@/api/community'
import PostEditor from '@/components/PostEditor.vue'

const router = useRouter()

// 数据
const posts = ref([])
const hotTopics = ref([])
const loading = ref(false)
const submitting = ref(false)
const showCreateDialog = ref(false)

// 筛选条件
const activeCategory = ref('all')
const keyword = ref('')
const sortBy = ref('latest')
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)

// 表单
const postFormRef = ref(null)
const postForm = ref({
  title: '',
  content: '',
  category: '',
  tags: ''
})

const postRules = {
  title: [
    { required: true, message: '请输入标题', trigger: 'blur' },
    { min: 1, max: 200, message: '标题长度在1-200个字符', trigger: 'blur' }
  ],
  category: [
    { required: true, message: '请选择分类', trigger: 'change' }
  ],
  content: [
    { required: true, message: '请输入内容', trigger: 'blur' },
    { min: 10, message: '内容至少10个字符', trigger: 'blur' }
  ]
}

// 加载帖子列表
const loadPosts = async () => {
  loading.value = true
  try {
    const params = {
      page: page.value,
      page_size: pageSize.value,
      sort_by: sortBy.value
    }
    
    if (activeCategory.value !== 'all') {
      params.category = activeCategory.value
    }
    
    if (keyword.value) {
      params.keyword = keyword.value
    }
    
    const response = await getPosts(params)
    if (response) {
      posts.value = response.posts || []
      total.value = response.total || 0
    } else {
      posts.value = []
      total.value = 0
    }
  } catch (error) {
    console.error('加载帖子失败', error)
    ElMessage.error('加载帖子失败')
    posts.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

// 加载热门话题
const loadHotTopics = async () => {
  try {
    const response = await getHotTopics()
    if (response) {
      hotTopics.value = response.slice(0, 8) // 只显示前8个
    }
  } catch (error) {
    console.error('加载热门话题失败', error)
    hotTopics.value = []
  }
}

// 分类变化
const handleCategoryChange = () => {
  page.value = 1
  loadPosts()
}

// 搜索
let searchTimer = null
const handleSearch = () => {
  clearTimeout(searchTimer)
  searchTimer = setTimeout(() => {
    page.value = 1
    loadPosts()
  }, 500)
}

// 按标签搜索
const searchByTag = (tag) => {
  keyword.value = tag
  page.value = 1
  loadPosts()
}

// 解析图片JSON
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

// 发帖成功回调
const handlePostSuccess = () => {
  showCreateDialog.value = false
  page.value = 1
  loadPosts()
}

// 提交帖子（已废弃，使用PostEditor组件）
const submitPost = async () => {
  if (!postFormRef.value) return
  
  await postFormRef.value.validate(async (valid) => {
    if (valid) {
      submitting.value = true
      try {
        await createPost(postForm.value)
        ElMessage.success('发布成功！获得10积分')
        showCreateDialog.value = false
        resetForm()
        page.value = 1
        await loadPosts()
      } catch (error) {
        console.error('发布帖子失败', error)
        ElMessage.error(error.response?.data?.detail || '发布失败')
      } finally {
        submitting.value = false
      }
    }
  })
}

// 重置表单
const resetForm = () => {
  postFormRef.value?.resetFields()
  postForm.value = {
    title: '',
    content: '',
    category: '',
    tags: ''
  }
}

// 跳转到详情
const goToDetail = (id) => {
  router.push(`/community/${id}`)
}

// 获取头像URL
const getUserAvatar = (avatar) => {
  if (!avatar) return ''
  return `http://localhost:8000${avatar}`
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
  if (!time) return ''
  
  const now = new Date()
  const postTime = new Date(time)
  const diff = now - postTime
  
  const minute = 60 * 1000
  const hour = 60 * minute
  const day = 24 * hour
  
  if (diff < 0) {
    // 未来时间，显示绝对时间
    return postTime.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    })
  } else if (diff < minute) {
    return '刚刚'
  } else if (diff < hour) {
    return `${Math.floor(diff / minute)}分钟前`
  } else if (diff < day) {
    return `${Math.floor(diff / hour)}小时前`
  } else if (diff < 2 * day) {
    return `昨天 ${postTime.toLocaleTimeString('zh-CN', {hour: '2-digit', minute: '2-digit'})}`
  } else if (diff < 7 * day) {
    return `${Math.floor(diff / day)}天前`
  } else {
    return postTime.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit'
    })
  }
}

onMounted(() => {
  loadPosts()
  loadHotTopics()
})
</script>

<style scoped lang="scss">
.community-container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.community-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 30px;
  
  .header-left {
    h1 {
      margin: 0 0 10px;
      font-size: 32px;
      color: #303133;
    }
    
    .subtitle {
      margin: 0;
      color: #909399;
      font-size: 14px;
    }
  }
}

.hot-topics {
  background: linear-gradient(135deg, #fff5f5 0%, #fff8f0 100%);
  padding: 15px 20px;
  border-radius: 12px;
  margin-bottom: 20px;
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 10px;
  
  .topic-label {
    font-weight: 600;
    color: #e6a23c;
    margin-right: 5px;
  }
  
  .topic-tag {
    cursor: pointer;
    transition: all 0.3s;
    
    &:hover {
      transform: scale(1.05);
    }
  }
}

.filter-section {
  background: white;
  padding: 20px;
  border-radius: 12px;
  margin-bottom: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  
  .filter-tools {
    display: flex;
    align-items: center;
    margin-top: 15px;
  }
}

.posts-list {
  min-height: 400px;
}

.post-item {
  background: white;
  padding: 20px;
  margin-bottom: 15px;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  cursor: pointer;
  transition: all 0.3s;
  position: relative;
  
  &:hover {
    transform: translateY(-3px);
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.1);
  }
  
  .pin-tag, .essence-tag {
    position: absolute;
    top: 15px;
    right: 15px;
  }
  
  .essence-tag {
    right: 80px;
  }
  
  .post-title {
    font-size: 18px;
    font-weight: 600;
    color: #303133;
    margin: 0 0 10px;
  }
  
  .post-excerpt {
    color: #606266;
    line-height: 1.6;
    margin: 0 0 15px;
  }
  
  .post-images {
    display: flex;
    gap: 8px;
    margin-bottom: 15px;
    
    .thumbnail {
      width: 80px;
      height: 80px;
      object-fit: cover;
      border-radius: 4px;
      cursor: pointer;
      
      &:hover {
        opacity: 0.8;
      }
    }
    
    .more-images {
      width: 80px;
      height: 80px;
      border-radius: 4px;
      background: #f5f7fa;
      display: flex;
      align-items: center;
      justify-content: center;
      color: #909399;
      font-size: 14px;
    }
  }
  
  .post-meta {
    display: flex;
    justify-content: space-between;
    align-items: center;
    font-size: 13px;
    color: #909399;
    
    .meta-left {
      display: flex;
      align-items: center;
      gap: 10px;
      flex: 1;
      
      .author-name {
        font-weight: 500;
        color: #606266;
      }
      
      .tags {
        display: flex;
        gap: 5px;
        flex-wrap: wrap;
        
        .tag-item {
          cursor: pointer;
        }
      }
    }
    
    .meta-right {
      display: flex;
      align-items: center;
      gap: 15px;
      
      .stat-item {
        display: flex;
        align-items: center;
        gap: 3px;
        
        .liked {
          color: #f56c6c;
        }
      }
      
      .time {
        margin-left: 5px;
      }
    }
  }
}

.pagination {
  display: flex;
  justify-content: center;
  margin-top: 30px;
}

.empty-state {
  padding: 60px 0;
}
</style>
