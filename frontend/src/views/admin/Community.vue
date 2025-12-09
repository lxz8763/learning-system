<template>
  <div class="community-manage-container">
    <div class="header">
      <h1>💬 社区管理</h1>
      <div class="stats-cards">
        <el-card>
          <div class="stat-item">
            <div class="stat-value">{{ stats.total_posts }}</div>
            <div class="stat-label">总帖子数</div>
          </div>
        </el-card>
        <el-card>
          <div class="stat-item">
            <div class="stat-value">{{ stats.total_comments }}</div>
            <div class="stat-label">总评论数</div>
          </div>
        </el-card>
        <el-card>
          <div class="stat-item">
            <div class="stat-value">{{ stats.total_users }}</div>
            <div class="stat-label">活跃用户</div>
          </div>
        </el-card>
        <el-card>
          <div class="stat-item">
            <div class="stat-value">{{ stats.today_posts }}</div>
            <div class="stat-label">今日新帖</div>
          </div>
        </el-card>
      </div>
    </div>

    <!-- 筛选区 -->
    <el-card class="filter-card">
      <el-form :inline="true">
        <el-form-item label="分类">
          <el-select v-model="filters.category" @change="loadPosts" clearable placeholder="全部">
            <el-option label="学习交流" value="learning" />
            <el-option label="校园生活" value="campus" />
            <el-option label="资源分享" value="resource" />
            <el-option label="问答求助" value="qa" />
            <el-option label="随便聊聊" value="chat" />
          </el-select>
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filters.status" @change="loadPosts" clearable placeholder="全部">
            <el-option label="正常" value="normal" />
            <el-option label="已删除" value="deleted" />
            <el-option label="已置顶" value="pinned" />
            <el-option label="精华" value="essence" />
          </el-select>
        </el-form-item>
        <el-form-item label="关键词">
          <el-input
            v-model="filters.keyword"
            placeholder="搜索标题或内容"
            @input="handleSearch"
            clearable
            style="width: 200px"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="loadPosts">查询</el-button>
          <el-button @click="resetFilters">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>

    <!-- 帖子列表 -->
    <el-card class="table-card">
      <el-table :data="posts" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column label="标题" min-width="200">
          <template #default="{ row }">
            <div class="title-cell">
              <el-tag v-if="row.is_pinned" type="warning" size="small">置顶</el-tag>
              <el-tag v-if="row.is_essence" type="success" size="small">精华</el-tag>
              <el-tag v-if="row.is_deleted" type="danger" size="small">已删除</el-tag>
              <span>{{ row.title }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="分类" width="100">
          <template #default="{ row }">
            <el-tag :type="getCategoryType(row.category)" size="small">
              {{ getCategoryLabel(row.category) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="作者" width="120">
          <template #default="{ row }">
            {{ row.user?.username || '匿名' }}
          </template>
        </el-table-column>
        <el-table-column label="数据" width="200">
          <template #default="{ row }">
            <div class="stats-cell">
              <span>👁 {{ row.view_count }}</span>
              <span>💬 {{ row.comment_count }}</span>
              <span>❤️ {{ row.like_count }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="创建时间" width="160">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="280" fixed="right">
          <template #default="{ row }">
            <el-button
              v-if="!row.is_pinned"
              type="warning"
              size="small"
              @click="handlePin(row, true)"
            >
              置顶
            </el-button>
            <el-button
              v-else
              type="info"
              size="small"
              @click="handlePin(row, false)"
            >
              取消置顶
            </el-button>
            
            <el-button
              v-if="!row.is_essence"
              type="success"
              size="small"
              @click="handleEssence(row, true)"
            >
              设为精华
            </el-button>
            <el-button
              v-else
              type="info"
              size="small"
              @click="handleEssence(row, false)"
            >
              取消精华
            </el-button>
            
            <el-button
              v-if="!row.is_deleted"
              type="danger"
              size="small"
              @click="handleDelete(row)"
            >
              删除
            </el-button>
            <el-button
              v-else
              type="success"
              size="small"
              @click="handleRestore(row)"
            >
              恢复
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination
          v-model:current-page="page"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          @current-change="loadPosts"
          @size-change="loadPosts"
        />
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { getPosts, updatePost, deletePost } from '@/api/community'

const loading = ref(false)
const posts = ref([])
const page = ref(1)
const pageSize = ref(20)
const total = ref(0)

const stats = ref({
  total_posts: 0,
  total_comments: 0,
  total_users: 0,
  today_posts: 0
})

const filters = ref({
  category: '',
  status: '',
  keyword: ''
})

// 加载帖子列表
const loadPosts = async () => {
  loading.value = true
  try {
    const params = {
      page: page.value,
      page_size: pageSize.value
    }
    
    if (filters.value.category) {
      params.category = filters.value.category
    }
    
    if (filters.value.keyword) {
      params.keyword = filters.value.keyword
    }
    
    const { data } = await getPosts(params)
    
    // 根据状态筛选
    let filteredPosts = data.posts
    if (filters.value.status === 'deleted') {
      filteredPosts = filteredPosts.filter(p => p.is_deleted)
    } else if (filters.value.status === 'pinned') {
      filteredPosts = filteredPosts.filter(p => p.is_pinned)
    } else if (filters.value.status === 'essence') {
      filteredPosts = filteredPosts.filter(p => p.is_essence)
    } else if (filters.value.status === 'normal') {
      filteredPosts = filteredPosts.filter(p => !p.is_deleted && !p.is_pinned && !p.is_essence)
    }
    
    posts.value = filteredPosts
    total.value = data.total
    
    // 更新统计
    updateStats(data.posts)
  } catch (error) {
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

// 更新统计
const updateStats = (allPosts) => {
  stats.value.total_posts = allPosts.length
  stats.value.total_comments = allPosts.reduce((sum, p) => sum + p.comment_count, 0)
  
  const today = new Date().toDateString()
  stats.value.today_posts = allPosts.filter(p => {
    return new Date(p.created_at).toDateString() === today
  }).length
  
  const uniqueUsers = new Set(allPosts.map(p => p.author?.id))
  stats.value.total_users = uniqueUsers.size
}

// 置顶/取消置顶
const handlePin = async (row, isPinned) => {
  try {
    await updatePost(row.id, {
      title: row.title,
      content: row.content,
      category: row.category,
      tags: row.tags,
      is_pinned: isPinned
    })
    ElMessage.success(isPinned ? '置顶成功' : '取消置顶成功')
    loadPosts()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

// 设为精华/取消精华
const handleEssence = async (row, isEssence) => {
  try {
    await updatePost(row.id, {
      title: row.title,
      content: row.content,
      category: row.category,
      tags: row.tags,
      is_essence: isEssence
    })
    ElMessage.success(isEssence ? '设为精华成功' : '取消精华成功')
    loadPosts()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

// 删除
const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm('确定要删除这篇帖子吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await deletePost(row.id)
    ElMessage.success('删除成功')
    loadPosts()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 恢复（实际上需要后端支持恢复接口，这里只是示例）
const handleRestore = async (row) => {
  try {
    await updatePost(row.id, {
      title: row.title,
      content: row.content,
      category: row.category,
      tags: row.tags,
      is_deleted: false
    })
    ElMessage.success('恢复成功')
    loadPosts()
  } catch (error) {
    ElMessage.error('恢复失败')
  }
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

// 重置筛选
const resetFilters = () => {
  filters.value = {
    category: '',
    status: '',
    keyword: ''
  }
  page.value = 1
  loadPosts()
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
    learning: '学习',
    campus: '校园',
    resource: '资源',
    qa: '问答',
    chat: '闲聊'
  }
  return labelMap[category] || category
}

// 格式化时间
const formatTime = (time) => {
  return new Date(time).toLocaleString('zh-CN')
}

onMounted(() => {
  loadPosts()
})
</script>

<style scoped lang="scss">
.community-manage-container {
  padding: 20px;
}

.header {
  margin-bottom: 20px;
  
  h1 {
    margin: 0 0 20px;
    font-size: 24px;
    color: #303133;
  }
  
  .stats-cards {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 20px;
    
    .stat-item {
      text-align: center;
      
      .stat-value {
        font-size: 32px;
        font-weight: 700;
        color: #409eff;
        margin-bottom: 10px;
      }
      
      .stat-label {
        font-size: 14px;
        color: #909399;
      }
    }
  }
}

.filter-card {
  margin-bottom: 20px;
}

.table-card {
  .title-cell {
    display: flex;
    align-items: center;
    gap: 8px;
    
    span {
      flex: 1;
      overflow: hidden;
      text-overflow: ellipsis;
      white-space: nowrap;
    }
  }
  
  .stats-cell {
    display: flex;
    gap: 10px;
    font-size: 13px;
    
    span {
      white-space: nowrap;
    }
  }
}

.pagination {
  display: flex;
  justify-content: center;
  margin-top: 20px;
}
</style>
