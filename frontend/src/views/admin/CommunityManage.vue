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
        <el-card>
          <div class="stat-item">
            <div class="stat-value" :class="{ warning: stats.pending_posts > 0 }">
              {{ stats.pending_posts }}
            </div>
            <div class="stat-label">待审核</div>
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
            <el-option label="待审核" value="pending" />
            <el-option label="已拒绝" value="rejected" />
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
              <el-tag v-if="row.status === 'pending'" type="info" size="small">待审核</el-tag>
              <el-tag v-if="row.status === 'rejected'" type="danger" size="small">已拒绝</el-tag>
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
        <el-table-column label="发布时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="450" fixed="right">
          <template #default="{ row }">
            <el-button
              size="small"
              @click="handleView(row)"
            >
              查看
            </el-button>
            <el-button
              v-if="row.status === 'pending'"
              type="success"
              size="small"
              @click="handleApprove(row)"
            >
              通过
            </el-button>
            <el-button
              v-if="row.status === 'pending'"
              type="danger"
              size="small"
              @click="handleReject(row)"
            >
              拒绝
            </el-button>
            <el-button
              v-if="!row.is_deleted && row.status === 'approved'"
              :type="row.is_pinned ? 'warning' : 'default'"
              size="small"
              @click="handlePin(row)"
            >
              {{ row.is_pinned ? '取消置顶' : '置顶' }}
            </el-button>
            <el-button
              v-if="!row.is_deleted && row.status === 'approved'"
              :type="row.is_essence ? 'success' : 'default'"
              size="small"
              @click="handleEssence(row)"
            >
              {{ row.is_essence ? '取消精华' : '设为精华' }}
            </el-button>
            <el-button
              v-if="row.is_deleted"
              type="success"
              size="small"
              @click="handleRestore(row)"
            >
              恢复
            </el-button>
            <el-button
              v-if="!row.is_deleted"
              type="danger"
              size="small"
              @click="handleDelete(row)"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination
          v-model:current-page="page"
          :page-size="pageSize"
          :total="total"
          layout="total, prev, pager, next"
          @current-change="handlePageChange"
        />
      </div>
    </el-card>

    <!-- 帖子详情对话框 -->
    <el-dialog
      v-model="showDetailDialog"
      title="帖子详情"
      width="800px"
    >
      <div v-if="currentPost" class="post-detail">
        <div class="detail-header">
          <h2>{{ currentPost.title }}</h2>
          <div class="meta-info">
            <el-tag :type="getCategoryType(currentPost.category)" size="small">
              {{ getCategoryLabel(currentPost.category) }}
            </el-tag>
            <el-tag v-if="currentPost.is_pinned" type="warning" size="small">置顶</el-tag>
            <el-tag v-if="currentPost.is_essence" type="success" size="small">精华</el-tag>
            <el-tag v-if="currentPost.is_deleted" type="danger" size="small">已删除</el-tag>
          </div>
        </div>
        
        <div class="detail-info">
          <div class="info-item">
            <span class="label">作者：</span>
            <span>{{ currentPost.user?.username || '匿名' }}</span>
          </div>
          <div class="info-item">
            <span class="label">发布时间：</span>
            <span>{{ formatTime(currentPost.created_at) }}</span>
          </div>
          <div class="info-item">
            <span class="label">标签：</span>
            <span>{{ currentPost.tags || '无' }}</span>
          </div>
          <div class="info-item">
            <span class="label">数据：</span>
            <span>浏览 {{ currentPost.view_count }} · 评论 {{ currentPost.comment_count }} · 点赞 {{ currentPost.like_count }}</span>
          </div>
        </div>

        <div class="detail-content">
          <h3>内容</h3>
          <div class="content-text">{{ currentPost.content }}</div>
        </div>
      </div>
      
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="showDetailDialog = false">关闭</el-button>
          <el-button
            v-if="currentPost && !currentPost.is_deleted"
            :type="currentPost.is_pinned ? 'warning' : 'primary'"
            @click="handlePin(currentPost); showDetailDialog = false"
          >
            {{ currentPost.is_pinned ? '取消置顶' : '置顶' }}
          </el-button>
          <el-button
            v-if="currentPost && !currentPost.is_deleted"
            :type="currentPost.is_essence ? 'success' : 'primary'"
            @click="handleEssence(currentPost); showDetailDialog = false"
          >
            {{ currentPost.is_essence ? '取消精华' : '设为精华' }}
          </el-button>
          <el-button
            v-if="currentPost"
            type="danger"
            @click="handleDelete(currentPost); showDetailDialog = false"
          >
            删除
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  getAdminStats, getAdminPosts, togglePinPost, toggleEssencePost,
  adminDeletePost, restorePost, approvePost, rejectPost
} from '@/api/community'

const loading = ref(false)
const posts = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)

const showDetailDialog = ref(false)
const currentPost = ref(null)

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

// 加载统计数据
const loadStats = async () => {
  try {
    const data = await getAdminStats()
    stats.value = data
  } catch (error) {
    console.error('加载统计失败', error)
  }
}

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
    
    if (filters.value.status) {
      params.status = filters.value.status
    }
    
    if (filters.value.keyword) {
      params.keyword = filters.value.keyword
    }
    
    const data = await getAdminPosts(params)
    posts.value = data.posts
    total.value = data.total
  } catch (error) {
    ElMessage.error('加载失败')
  } finally {
    loading.value = false
  }
}

// 查看详情
const handleView = (row) => {
  currentPost.value = row
  showDetailDialog.value = true
}

// 置顶/取消置顶
const handlePin = async (row) => {
  try {
    const result = await togglePinPost(row.id)
    ElMessage.success(result.message)
    await loadPosts()
    await loadStats()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

// 设为精华/取消精华
const handleEssence = async (row) => {
  try {
    const result = await toggleEssencePost(row.id)
    ElMessage.success(result.message)
    await loadPosts()
    await loadStats()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

// 审核通过
const handleApprove = async (row) => {
  try {
    await approvePost(row.id)
    ElMessage.success('审核通过')
    await loadPosts()
    await loadStats()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

// 审核拒绝
const handleReject = async (row) => {
  try {
    await ElMessageBox.confirm('确定要拒绝这篇帖子吗？拒绝后帖子将被删除。', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await rejectPost(row.id)
    ElMessage.success('已拒绝该帖子')
    await loadPosts()
    await loadStats()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('操作失败')
    }
  }
}

// 删除
const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      `确定要${row.is_deleted ? '永久' : ''}删除这篇帖子吗？`,
      '提示',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await adminDeletePost(row.id, row.is_deleted)
    ElMessage.success('删除成功')
    await loadPosts()
    await loadStats()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 恢复
const handleRestore = async (row) => {
  try {
    await restorePost(row.id)
    ElMessage.success('恢复成功')
    await loadPosts()
    await loadStats()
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

// 分页改变
const handlePageChange = (newPage) => {
  page.value = newPage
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
  loadStats()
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
        
        &.warning {
          color: #f56c6c;
        }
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

.post-detail {
  .detail-header {
    margin-bottom: 20px;
    padding-bottom: 15px;
    border-bottom: 1px solid #eee;
    
    h2 {
      margin: 0 0 10px;
      font-size: 20px;
      color: #303133;
    }
    
    .meta-info {
      display: flex;
      gap: 8px;
    }
  }
  
  .detail-info {
    margin-bottom: 20px;
    
    .info-item {
      margin-bottom: 10px;
      font-size: 14px;
      color: #606266;
      
      .label {
        font-weight: 500;
        color: #909399;
      }
    }
  }
  
  .detail-content {
    h3 {
      margin: 0 0 10px;
      font-size: 16px;
      color: #303133;
    }
    
    .content-text {
      padding: 15px;
      background: #f5f7fa;
      border-radius: 4px;
      line-height: 1.8;
      color: #606266;
      white-space: pre-wrap;
      word-break: break-word;
    }
  }
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

</style>
