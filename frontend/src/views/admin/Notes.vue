<template>
  <div class="notes-management">
    <!-- 筛选工具栏 -->
    <div class="filter-bar">
      <el-input
        v-model="search"
        placeholder="搜索笔记标题或内容"
        prefix-icon="Search"
        clearable
        style="width: 300px"
        @input="fetchNotes"
      />
      <el-select v-model="filterUser" placeholder="筛选用户" clearable style="width: 150px" @change="fetchNotes">
        <el-option v-for="user in users" :key="user.id" :label="user.username" :value="user.id" />
      </el-select>
      <el-select v-model="filterCategory" placeholder="筛选分类" clearable style="width: 150px" @change="fetchNotes">
        <el-option v-for="cat in categories" :key="cat" :label="cat" :value="cat" />
      </el-select>
    </div>
    
    <!-- 笔记列表 -->
    <div class="notes-table">
      <el-table :data="notes" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="title" label="标题" min-width="200">
          <template #default="{ row }">
            <div class="note-title">
              <span>{{ row.title }}</span>
              <el-tag v-if="row.is_pinned" type="warning" size="small">置顶</el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="username" label="作者" width="120" />
        <el-table-column prop="category" label="分类" width="120">
          <template #default="{ row }">
            <el-tag size="small">{{ row.category || '未分类' }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="标签" width="200">
          <template #default="{ row }">
            <div class="tags-cell">
              <el-tag 
                v-for="tag in (row.tags || [])" 
                :key="tag.id" 
                :color="tag.color"
                size="small"
                effect="dark"
              >
                {{ tag.name }}
              </el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="{ row }">
            <el-button text type="primary" size="small" @click="viewNote(row)">
              查看
            </el-button>
            <el-button text type="danger" size="small" @click="deleteNote(row)">
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 分页 -->
      <el-pagination
        v-model:current-page="page"
        v-model:page-size="pageSize"
        :total="total"
        :page-sizes="[10, 20, 50]"
        layout="total, sizes, prev, pager, next"
        @size-change="fetchNotes"
        @current-change="fetchNotes"
        style="margin-top: 20px; justify-content: flex-end;"
      />
    </div>
    
    <!-- 查看笔记弹窗 -->
    <el-dialog v-model="showViewDialog" :title="currentNote?.title" width="700px">
      <div v-if="currentNote" class="note-detail">
        <div class="note-meta">
          <span><el-icon><User /></el-icon> {{ currentNote.username }}</span>
          <span><el-icon><Calendar /></el-icon> {{ formatTime(currentNote.created_at) }}</span>
          <span><el-icon><Folder /></el-icon> {{ currentNote.category || '未分类' }}</span>
        </div>
        <div class="note-content" v-html="currentNote.content"></div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { User, Calendar, Folder } from '@element-plus/icons-vue'
import { adminApi } from '@/api/admin'

const loading = ref(false)
const search = ref('')
const filterUser = ref('')
const filterCategory = ref('')
const page = ref(1)
const pageSize = ref(10)
const total = ref(0)

const notes = ref([])
const users = ref([])
const categories = ref([])
const currentNote = ref(null)
const showViewDialog = ref(false)

// 格式化时间
const formatTime = (time) => {
  if (!time) return '-'
  const d = new Date(time)
  return d.toLocaleString('zh-CN')
}

// 获取笔记列表
const fetchNotes = async () => {
  loading.value = true
  try {
    const data = await adminApi.getNotes({
      page: page.value,
      pageSize: pageSize.value,
      search: search.value,
      userId: filterUser.value,
      category: filterCategory.value
    })
    notes.value = data.notes || []
    total.value = data.total || 0
    users.value = data.users || []
    categories.value = data.categories || []
  } catch (error) {
    // 模拟数据
    notes.value = [
      { 
        id: 1, 
        title: 'Vue 3 学习笔记', 
        content: '<p>Vue 3 的核心特性包括 Composition API...</p>', 
        username: 'lxz',
        category: '前端开发',
        tags: [{ id: 1, name: 'Vue', color: '#42b883' }],
        is_pinned: true,
        created_at: new Date().toISOString()
      },
      { 
        id: 2, 
        title: '四级高频词汇总结', 
        content: '<p>abandon - 放弃...</p>', 
        username: 'lxz',
        category: '英语学习',
        tags: [{ id: 2, name: 'CET4', color: '#409eff' }],
        is_pinned: false,
        created_at: new Date(Date.now() - 86400000).toISOString()
      },
      { 
        id: 3, 
        title: 'Python 数据分析', 
        content: '<p>pandas 常用操作...</p>', 
        username: 'test',
        category: '编程语言',
        tags: [{ id: 3, name: 'Python', color: '#ffc107' }],
        is_pinned: false,
        created_at: new Date(Date.now() - 172800000).toISOString()
      }
    ]
    total.value = 3
    users.value = [{ id: 1, username: 'lxz' }, { id: 2, username: 'test' }]
    categories.value = ['前端开发', '英语学习', '编程语言']
  } finally {
    loading.value = false
  }
}

// 查看笔记
const viewNote = (note) => {
  currentNote.value = note
  showViewDialog.value = true
}

// 删除笔记
const deleteNote = async (note) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除笔记 "${note.title}" 吗？此操作不可恢复！`,
      '警告',
      { confirmButtonText: '删除', cancelButtonText: '取消', type: 'warning' }
    )
    await adminApi.deleteNote(note.id)
    ElMessage.success('删除成功')
    fetchNotes()
  } catch (e) {
    if (e !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  fetchNotes()
})
</script>

<style scoped>
.notes-management {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.filter-bar {
  display: flex;
  gap: 12px;
  background: #fff;
  padding: 16px 20px;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.04);
}

.notes-table {
  background: #fff;
  padding: 20px;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.04);
}

.note-title {
  display: flex;
  align-items: center;
  gap: 8px;
}

.tags-cell {
  display: flex;
  flex-wrap: wrap;
  gap: 4px;
}

.note-detail {
  padding: 0 10px;
}

.note-meta {
  display: flex;
  gap: 20px;
  color: #999;
  font-size: 14px;
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid #eee;
}

.note-meta span {
  display: flex;
  align-items: center;
  gap: 4px;
}

.note-content {
  line-height: 1.8;
  color: #333;
}
</style>
