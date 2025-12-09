<template>
  <div class="notes-page">
    <!-- 页面头部 -->
    <div class="page-header">
      <h2>📝 学习笔记</h2>
      <div class="header-actions">
        <el-button @click="showCategoryManager = true">
          <el-icon><FolderOpened /></el-icon>
          管理类别
        </el-button>
        <el-button @click="showCardSettings = true">
          <el-icon><Setting /></el-icon>
          卡片设置
        </el-button>
        <el-button type="primary" @click="createNewNote">
          <el-icon><Plus /></el-icon>
          新建笔记
        </el-button>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-cards">
      <div 
        class="stat-card" 
        :class="{ active: activeCardFilter === 'all' }"
        @click="filterByCard('all')"
      >
        <div class="stat-number">{{ notes.length }}</div>
        <div class="stat-label">全部笔记</div>
      </div>
      <div 
        class="stat-card starred" 
        :class="{ active: activeCardFilter === 'starred' }"
        @click="filterByCard('starred')"
      >
        <div class="stat-number">{{ starredCount }}</div>
        <div class="stat-label">⭐ 收藏笔记</div>
      </div>
      <!-- 动态类别卡片 -->
      <div 
        v-for="cat in visibleCategories" 
        :key="cat.id || cat.name"
        class="stat-card category-card"
        :class="{ active: activeCardFilter === cat.name }"
        :style="{ background: getCategoryGradient(cat.color) }"
        @click="filterByCard(cat.name)"
      >
        <div class="stat-number">{{ getCategoryCount(cat.name) }}</div>
        <div class="stat-label">{{ cat.icon }} {{ cat.name }}</div>
      </div>
    </div>

    <!-- 筛选栏 -->
    <div class="filter-bar">
      <el-input
        v-model="searchText"
        placeholder="搜索笔记..."
        prefix-icon="Search"
        clearable
        style="width: 300px"
      />
      <el-select v-model="filterCategory" placeholder="选择分类" clearable style="width: 150px">
        <el-option label="全部分类" value="" />
        <el-option 
          v-for="cat in allCategories" 
          :key="cat.name" 
          :label="`${cat.icon} ${cat.name}`" 
          :value="cat.name" 
        />
      </el-select>
      <el-checkbox v-model="showStarredOnly">只看收藏</el-checkbox>
      <el-button v-if="activeCardFilter" type="info" size="small" @click="clearCardFilter">
        清除筛选
      </el-button>
    </div>

    <!-- 主内容区 - 使用 splitpanes -->
    <Splitpanes class="default-theme notes-splitpanes">
      <!-- 左侧面板：笔记列表 + 标签 -->
      <Pane :size="30" :min-size="20" :max-size="50">
        <div class="left-panel">
          <!-- 笔记列表 -->
          <div class="notes-list">
            <div
              v-for="note in filteredNotes"
              :key="note.id"
              class="note-item"
              :class="{ active: selectedNote?.id === note.id }"
              @click="selectNote(note)"
            >
              <div class="note-header">
                <span class="note-category" :style="{ background: getCategoryColor(note.category) }">
                  {{ getCategoryIcon(note.category) }} {{ note.category }}
                </span>
                <el-icon
                  class="star-icon"
                  :class="{ starred: note.is_starred }"
                  @click.stop="toggleStar(note)"
                >
                  <StarFilled v-if="note.is_starred" />
                  <Star v-else />
                </el-icon>
              </div>
              <h4 class="note-title">{{ note.title || '无标题' }}</h4>
              <p class="note-preview">{{ getPreviewText(note.content) }}</p>
              <!-- 显示标签 -->
              <div class="note-tags" v-if="note.tagList && note.tagList.length > 0">
                <span 
                  v-for="tag in note.tagList.slice(0, 3)" 
                  :key="tag.id" 
                  class="mini-tag"
                  :style="{ background: tag.color }"
                >
                  {{ tag.name }}
                </span>
                <span v-if="note.tagList.length > 3" class="more-tags">+{{ note.tagList.length - 3 }}</span>
              </div>
              <div class="note-meta">
                <span>{{ formatDate(note.updated_at) }}</span>
              </div>
            </div>
            <el-empty v-if="filteredNotes.length === 0" description="暂无笔记" />
          </div>

          <!-- 标签区域 -->
          <div class="tags-section">
            <div class="tags-header">
              <span>🏷️ 标签</span>
              <el-button size="small" text @click="showTagDialog = true">
                <el-icon><Plus /></el-icon>
              </el-button>
            </div>
            <div class="tags-list">
              <div 
                v-for="tag in tags" 
                :key="tag.id"
                class="tag-item"
                :class="{ active: selectedTagId === tag.id }"
                @click="filterByTag(tag)"
              >
                <span class="tag-color" :style="{ background: tag.color }"></span>
                <span class="tag-name">{{ tag.name }}</span>
                <span class="tag-count">{{ tag.note_count }}</span>
                <el-icon 
                  class="tag-delete" 
                  @click.stop="confirmDeleteTag(tag)"
                >
                  <Close />
                </el-icon>
              </div>
              <div 
                v-if="selectedTagId" 
                class="tag-item clear-filter"
                @click="clearTagFilter"
              >
                <span class="tag-name">清除筛选</span>
              </div>
              <div v-if="tags.length === 0" class="no-tags">暂无标签</div>
            </div>
          </div>
        </div>
      </Pane>

      <!-- 右侧面板：笔记详情 -->
      <Pane :size="70">
        <div class="note-detail" v-if="selectedNote">
          <!-- 查看模式 -->
          <div v-if="!isEditing" class="view-mode">
            <div class="detail-header">
              <div class="title-section">
                <span class="category-tag" :style="{ background: getCategoryColor(selectedNote.category) }">
                  {{ getCategoryIcon(selectedNote.category) }} {{ selectedNote.category }}
                </span>
                <h3>{{ selectedNote.title || '无标题' }}</h3>
              </div>
              <div class="action-buttons">
                <el-button @click="openFullscreen('view')">
                  <el-icon><FullScreen /></el-icon>
                  全屏
                </el-button>
                <el-button type="primary" @click="startEdit">
                  <el-icon><Edit /></el-icon>
                  编辑
                </el-button>
                <el-button type="danger" @click="deleteNote">
                  <el-icon><Delete /></el-icon>
                  删除
                </el-button>
              </div>
            </div>
            <!-- 笔记标签 -->
            <div class="detail-tags">
              <span 
                v-for="tag in selectedNoteTags" 
                :key="tag.id" 
                class="detail-tag"
                :style="{ background: tag.color }"
              >
                {{ tag.name }}
                <el-icon class="remove-tag" @click="removeTagFromNote(tag.id)"><Close /></el-icon>
              </span>
              <el-popover placement="bottom" :width="280" trigger="click" ref="tagPopoverRef" :teleported="false">
                <template #reference>
                  <el-button size="small" text>
                    <el-icon><Plus /></el-icon> 添加标签
                  </el-button>
                </template>
                <div class="tag-selector" @click.stop>
                  <!-- 新建标签输入框 -->
                  <div class="new-tag-input" @click.stop>
                    <div class="tag-input-row">
                      <el-color-picker 
                        v-model="quickNewTag.color" 
                        size="small"
                        :teleported="false"
                        @click.stop
                      />
                      <el-input 
                        v-model="quickNewTag.name" 
                        placeholder="输入标签名，回车创建"
                        size="small"
                        @keyup.enter="quickAddTag"
                        style="flex: 1"
                      />
                      <el-button size="small" @click.stop="quickAddTag" :disabled="!quickNewTag.name.trim()">
                        添加
                      </el-button>
                    </div>
                  </div>
                  <el-divider v-if="availableTags.length > 0">已有标签</el-divider>
                  <div 
                    v-for="tag in availableTags" 
                    :key="tag.id" 
                    class="tag-option"
                    @click="addTagToNote(tag.id)"
                  >
                    <span class="tag-color" :style="{ background: tag.color }"></span>
                    {{ tag.name }}
                  </div>
                  <div v-if="availableTags.length === 0 && !quickNewTag.name" class="no-tags">
                    输入标签名创建新标签
                  </div>
                </div>
              </el-popover>
            </div>
            <div class="detail-meta">
              <span>创建: {{ formatDate(selectedNote.created_at) }}</span>
              <span>更新: {{ formatDate(selectedNote.updated_at) }}</span>
            </div>
            <div class="detail-content markdown-body" v-html="renderedContent"></div>
          </div>

          <!-- 编辑模式 -->
          <div v-else class="edit-mode">
            <div class="edit-header">
              <el-input
                v-model="editForm.title"
                placeholder="笔记标题"
                class="title-input"
              />
              <el-select v-model="editForm.category" class="category-select">
                <el-option 
                  v-for="cat in allCategories" 
                  :key="cat.name" 
                  :label="`${cat.icon} ${cat.name}`" 
                  :value="cat.name" 
                />
              </el-select>
              <div class="edit-actions">
                <el-button size="small" @click="openFullscreen('edit')">
                  <el-icon><FullScreen /></el-icon>
                  全屏
                </el-button>
                <el-button size="small" @click="togglePreview">
                  {{ showPreview ? '编辑' : '预览' }}
                </el-button>
                <el-button size="small" type="primary" @click="saveNote">保存</el-button>
                <el-button size="small" @click="cancelEdit">取消</el-button>
              </div>
            </div>
            
            <!-- 编辑器区域 -->
            <Splitpanes class="editor-splitpanes" :class="{ 'preview-hidden': !showPreview }">
              <Pane :size="showPreview ? 50 : 100" :min-size="30">
                <div class="editor-container">
                  <el-input
                    v-model="editForm.content"
                    type="textarea"
                    placeholder="支持 Markdown 语法..."
                    :autosize="{ minRows: 20 }"
                    resize="none"
                  />
                </div>
              </Pane>
              <Pane v-if="showPreview" :size="50" :min-size="30">
                <div class="preview-container">
                  <div class="preview-label">预览</div>
                  <div class="preview-content markdown-body" v-html="editPreviewContent"></div>
                </div>
              </Pane>
            </Splitpanes>
          </div>
        </div>
        <div v-else class="no-selection">
          <el-empty description="选择一个笔记查看详情，或创建新笔记" />
        </div>
      </Pane>
    </Splitpanes>

    <!-- 类别管理弹窗 -->
    <el-dialog v-model="showCategoryManager" title="类别管理" width="500px">
      <div class="category-manager">
        <div class="category-form">
          <el-input v-model="newCategory.name" placeholder="类别名称" style="width: 150px" />
          <el-input v-model="newCategory.icon" placeholder="图标" style="width: 60px" />
          <el-color-picker v-model="newCategory.color" size="small" />
          <el-checkbox v-model="newCategory.is_visible">显示卡片</el-checkbox>
          <el-button type="primary" @click="addCategory">添加</el-button>
        </div>
        <div class="category-list">
          <div v-for="cat in customCategories" :key="cat.id" class="category-item">
            <span class="cat-icon" :style="{ color: cat.color }">{{ cat.icon }}</span>
            <span class="cat-name">{{ cat.name }}</span>
            <span class="cat-count">{{ cat.note_count }} 篇</span>
            <el-switch v-model="cat.is_visible" @change="updateCategoryVisibility(cat)" />
            <el-button size="small" text type="danger" @click="deleteCategoryItem(cat)">
              <el-icon><Delete /></el-icon>
            </el-button>
          </div>
        </div>
      </div>
    </el-dialog>

    <!-- 卡片设置弹窗 -->
    <el-dialog v-model="showCardSettings" title="卡片显示设置" width="400px">
      <div class="card-settings">
        <p>选择要在统计卡片中显示的类别：</p>
        <div v-for="cat in allCategories" :key="cat.name" class="setting-item">
          <el-checkbox 
            :model-value="cat.is_visible !== false" 
            @change="(val) => toggleCategoryVisible(cat, val)"
          >
            {{ cat.icon }} {{ cat.name }}
          </el-checkbox>
        </div>
      </div>
    </el-dialog>

    <!-- 新建标签弹窗 -->
    <el-dialog v-model="showTagDialog" title="新建标签" width="350px">
      <el-form>
        <el-form-item label="标签名称">
          <el-input v-model="newTag.name" placeholder="输入标签名称" />
        </el-form-item>
        <el-form-item label="标签颜色">
          <el-color-picker v-model="newTag.color" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showTagDialog = false">取消</el-button>
        <el-button type="primary" @click="addTag">创建</el-button>
      </template>
    </el-dialog>

    <!-- 全屏查看/编辑弹窗 -->
    <el-dialog 
      v-model="showFullscreen" 
      :title="fullscreenMode === 'view' ? (selectedNote?.title || '查看笔记') : '编辑笔记'"
      fullscreen
      :close-on-click-modal="false"
      class="fullscreen-dialog"
      :show-close="false"
    >
      <!-- 全屏查看模式 -->
      <div v-if="fullscreenMode === 'view'" class="fullscreen-view">
        <div class="fullscreen-top-bar">
          <div class="fullscreen-header">
            <span class="category-tag" :style="{ background: getCategoryColor(selectedNote?.category) }">
              {{ getCategoryIcon(selectedNote?.category) }} {{ selectedNote?.category }}
            </span>
            <h2>{{ selectedNote?.title || '无标题' }}</h2>
          </div>
          <div class="fullscreen-top-actions">
            <el-button type="primary" @click="switchToFullscreenEdit" size="default">
              <el-icon><Edit /></el-icon>
              编辑
            </el-button>
            <el-button @click="showFullscreen = false" size="default">关闭</el-button>
          </div>
        </div>
        <div class="fullscreen-meta">
          <span>创建: {{ formatDate(selectedNote?.created_at) }}</span>
          <span>更新: {{ formatDate(selectedNote?.updated_at) }}</span>
        </div>
        <div class="fullscreen-content markdown-body" v-html="renderedContent"></div>
      </div>

      <!-- 全屏编辑模式 -->
      <div v-else class="fullscreen-edit">
        <div class="fullscreen-edit-header">
          <el-input
            v-model="editForm.title"
            placeholder="笔记标题"
            style="width: 400px"
            size="large"
          />
          <el-select v-model="editForm.category" style="width: 150px" size="large">
            <el-option 
              v-for="cat in allCategories" 
              :key="cat.name" 
              :label="`${cat.icon} ${cat.name}`" 
              :value="cat.name" 
            />
          </el-select>
          <div class="fullscreen-edit-actions">
            <el-button @click="fullscreenShowPreview = !fullscreenShowPreview" size="default">
              {{ fullscreenShowPreview ? '纯编辑' : '预览' }}
            </el-button>
            <el-button type="primary" @click="saveNoteAndClose" size="default">
              保存并关闭
            </el-button>
            <el-button @click="showFullscreen = false" size="default">关闭</el-button>
          </div>
        </div>
        <Splitpanes class="fullscreen-splitpanes">
          <Pane :size="fullscreenShowPreview ? 50 : 100">
            <div class="fullscreen-editor">
              <el-input
                v-model="editForm.content"
                type="textarea"
                placeholder="支持 Markdown 语法..."
                resize="none"
                class="fullscreen-textarea"
              />
            </div>
          </Pane>
          <Pane v-if="fullscreenShowPreview" :size="50">
            <div class="fullscreen-preview">
              <div class="preview-label">预览</div>
              <div class="preview-content markdown-body" v-html="editPreviewContent"></div>
            </div>
          </Pane>
        </Splitpanes>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Edit, Delete, Star, StarFilled, Search, FolderOpened, Setting, Close, FullScreen } from '@element-plus/icons-vue'
import { Splitpanes, Pane } from 'splitpanes'
import 'splitpanes/dist/splitpanes.css'
import { marked } from 'marked'
import { noteApi } from '@/api/notes'
import { learningApi } from '@/api/learning'

// 默认类别
const defaultCategories = [
  { name: 'general', icon: '📋', color: '#909399', is_visible: true },
  { name: '课程', icon: '📚', color: '#409eff', is_visible: true },
  { name: '生活', icon: '🤩', color: '#67c23a', is_visible: true },
  { name: '技能', icon: '👍', color: '#e6a23c', is_visible: true }
]

// 状态
const notes = ref([])
const selectedNote = ref(null)
const isEditing = ref(false)
const showPreview = ref(true)
const searchText = ref('')
const filterCategory = ref('')
const showStarredOnly = ref(false)
const activeCardFilter = ref(null)
const selectedTagId = ref(null)

// 类别和标签
const customCategories = ref([])
const tags = ref([])
const selectedNoteTags = ref([])

// 弹窗控制
const showCategoryManager = ref(false)
const showCardSettings = ref(false)
const showTagDialog = ref(false)
const showFullscreen = ref(false)
const fullscreenMode = ref('view') // 'view' | 'edit'
const fullscreenShowPreview = ref(true)

// 新建表单
const newCategory = ref({ name: '', icon: '📁', color: '#409eff', is_visible: true })
const newTag = ref({ name: '', color: '#909399' })
const quickNewTag = ref({ name: '', color: '#909399' })
const tagPopoverRef = ref(null)

// 编辑表单
const editForm = ref({
  title: '',
  content: '',
  category: 'general'
})

// 计算属性
const allCategories = computed(() => {
  return [...defaultCategories, ...customCategories.value]
})

const visibleCategories = computed(() => {
  return allCategories.value.filter(cat => cat.is_visible !== false)
})

const starredCount = computed(() => notes.value.filter(n => n.is_starred).length)

const getCategoryCount = (categoryName) => {
  return notes.value.filter(n => n.category === categoryName).length
}

const filteredNotes = computed(() => {
  return notes.value.filter(note => {
    // 搜索过滤
    const matchSearch = !searchText.value || 
      note.title?.toLowerCase().includes(searchText.value.toLowerCase()) ||
      note.content?.toLowerCase().includes(searchText.value.toLowerCase())
    
    // 类别过滤
    const matchCategory = !filterCategory.value || note.category === filterCategory.value
    
    // 收藏过滤
    const matchStarred = !showStarredOnly.value || note.is_starred
    
    // 卡片过滤
    let matchCard = true
    if (activeCardFilter.value) {
      if (activeCardFilter.value === 'all') {
        matchCard = true
      } else if (activeCardFilter.value === 'starred') {
        matchCard = note.is_starred
      } else {
        matchCard = note.category === activeCardFilter.value
      }
    }
    
    // 标签过滤
    let matchTag = true
    if (selectedTagId.value && note.tagList) {
      matchTag = note.tagList.some(t => t.id === selectedTagId.value)
    }
    
    return matchSearch && matchCategory && matchStarred && matchCard && matchTag
  })
})

const availableTags = computed(() => {
  const usedIds = selectedNoteTags.value.map(t => t.id)
  return tags.value.filter(t => !usedIds.includes(t.id))
})

const renderedContent = computed(() => {
  if (!selectedNote.value?.content) return ''
  return marked(selectedNote.value.content)
})

const editPreviewContent = computed(() => {
  if (!editForm.value.content) return '<p style="color: #999">预览区域</p>'
  return marked(editForm.value.content)
})

// 方法
const getCategoryIcon = (categoryName) => {
  const cat = allCategories.value.find(c => c.name === categoryName)
  return cat?.icon || '📋'
}

const getCategoryColor = (categoryName) => {
  const cat = allCategories.value.find(c => c.name === categoryName)
  return cat?.color || '#909399'
}

const getCategoryGradient = (color) => {
  return `linear-gradient(135deg, ${color}20 0%, ${color}40 100%)`
}

const getPreviewText = (content) => {
  if (!content) return '暂无内容'
  const text = content.replace(/[#*`\[\]]/g, '').trim()
  return text.length > 50 ? text.substring(0, 50) + '...' : text
}

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  return date.toLocaleDateString('zh-CN', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  })
}

// 卡片点击筛选
const filterByCard = (filter) => {
  if (activeCardFilter.value === filter) {
    activeCardFilter.value = null
  } else {
    activeCardFilter.value = filter
  }
  filterCategory.value = ''
  showStarredOnly.value = false
  selectedTagId.value = null
}

const clearCardFilter = () => {
  activeCardFilter.value = null
}

// 标签筛选
const filterByTag = (tag) => {
  if (selectedTagId.value === tag.id) {
    selectedTagId.value = null
  } else {
    selectedTagId.value = tag.id
  }
  activeCardFilter.value = null
}

// 清除标签筛选
const clearTagFilter = () => {
  selectedTagId.value = null
}

// 确认删除标签
const confirmDeleteTag = async (tag) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除标签"${tag.name}"吗？这将从所有笔记中移除此标签。`,
      '删除标签',
      {
        confirmButtonText: '删除',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    await deleteTag(tag.id)
  } catch {
    // 用户取消
  }
}

// 删除标签
const deleteTag = async (tagId) => {
  try {
    await noteApi.deleteTag(tagId)
    ElMessage.success('标签已删除')
    await fetchTags()
    await fetchNotes()
    if (selectedTagId.value === tagId) {
      selectedTagId.value = null
    }
  } catch (error) {
    console.error('删除标签失败:', error)
    ElMessage.error('删除标签失败')
  }
}

// API 调用
const fetchNotes = async () => {
  try {
    const response = await noteApi.getNotes()
    notes.value = response || []
    // 为每个笔记获取标签
    for (const note of notes.value) {
      try {
        note.tagList = await noteApi.getNoteTags(note.id)
      } catch (e) {
        note.tagList = []
      }
    }
  } catch (error) {
    console.error('获取笔记失败:', error)
  }
}

const fetchCategories = async () => {
  try {
    const response = await noteApi.getCategories()
    customCategories.value = response || []
  } catch (error) {
    console.error('获取类别失败:', error)
  }
}

const fetchTags = async () => {
  try {
    const response = await noteApi.getTags()
    tags.value = response || []
  } catch (error) {
    console.error('获取标签失败:', error)
  }
}

const fetchSelectedNoteTags = async () => {
  if (!selectedNote.value?.id) {
    selectedNoteTags.value = []
    return
  }
  try {
    selectedNoteTags.value = await noteApi.getNoteTags(selectedNote.value.id)
  } catch (error) {
    selectedNoteTags.value = []
  }
}

const selectNote = (note) => {
  if (isEditing.value) {
    ElMessageBox.confirm('有未保存的更改，确定切换吗？', '提示', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }).then(() => {
      isEditing.value = false
      selectedNote.value = note
      fetchSelectedNoteTags()
    }).catch(() => {})
  } else {
    selectedNote.value = note
    fetchSelectedNoteTags()
  }
}

const createNewNote = () => {
  selectedNote.value = {
    id: null,
    title: '',
    content: '',
    category: 'general',
    is_starred: false
  }
  editForm.value = {
    title: '',
    content: '',
    category: 'general'
  }
  selectedNoteTags.value = []
  isEditing.value = true
}

const startEdit = () => {
  editForm.value = {
    title: selectedNote.value.title || '',
    content: selectedNote.value.content || '',
    category: selectedNote.value.category || 'general'
  }
  isEditing.value = true
}

const togglePreview = () => {
  showPreview.value = !showPreview.value
}

// 全屏功能
const openFullscreen = (mode) => {
  fullscreenMode.value = mode
  fullscreenShowPreview.value = true
  if (mode === 'edit' && !isEditing.value) {
    // 如果是从查看模式进入全屏编辑，需要先初始化表单
    editForm.value = {
      title: selectedNote.value?.title || '',
      content: selectedNote.value?.content || '',
      category: selectedNote.value?.category || 'general'
    }
  }
  showFullscreen.value = true
}

const switchToFullscreenEdit = () => {
  editForm.value = {
    title: selectedNote.value?.title || '',
    content: selectedNote.value?.content || '',
    category: selectedNote.value?.category || 'general'
  }
  fullscreenMode.value = 'edit'
}

const saveNoteAndClose = async () => {
  await saveNote()
  showFullscreen.value = false
}

const saveNote = async () => {
  try {
    if (selectedNote.value.id) {
      const response = await noteApi.updateNote(selectedNote.value.id, editForm.value)
      const index = notes.value.findIndex(n => n.id === selectedNote.value.id)
      if (index !== -1) {
        notes.value[index] = { ...response, tagList: notes.value[index].tagList }
      }
      selectedNote.value = response
      ElMessage.success('笔记已更新')
    } else {
      const response = await noteApi.createNote(editForm.value)
      response.tagList = []
      notes.value.unshift(response)
      selectedNote.value = response
      ElMessage.success('笔记已创建')
    }
    isEditing.value = false
  } catch (error) {
    console.error('保存笔记失败:', error)
    ElMessage.error('保存笔记失败')
  }
}

const cancelEdit = () => {
  if (selectedNote.value.id) {
    isEditing.value = false
  } else {
    selectedNote.value = null
    isEditing.value = false
  }
}

const deleteNote = async () => {
  try {
    await ElMessageBox.confirm('确定要删除这篇笔记吗？', '确认删除', {
      confirmButtonText: '删除',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await noteApi.deleteNote(selectedNote.value.id)
    notes.value = notes.value.filter(n => n.id !== selectedNote.value.id)
    selectedNote.value = null
    ElMessage.success('笔记已删除')
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除笔记失败:', error)
      ElMessage.error('删除笔记失败')
    }
  }
}

const toggleStar = async (note) => {
  try {
    const response = await noteApi.updateNote(note.id, {
      is_starred: !note.is_starred
    })
    const index = notes.value.findIndex(n => n.id === note.id)
    if (index !== -1) {
      notes.value[index] = { ...response, tagList: notes.value[index].tagList }
    }
    if (selectedNote.value?.id === note.id) {
      selectedNote.value = response
    }
  } catch (error) {
    console.error('更新收藏状态失败:', error)
    ElMessage.error('操作失败')
  }
}

// 类别管理
const addCategory = async () => {
  if (!newCategory.value.name.trim()) {
    ElMessage.warning('请输入类别名称')
    return
  }
  try {
    const response = await noteApi.createCategory(newCategory.value)
    customCategories.value.push(response)
    newCategory.value = { name: '', icon: '📁', color: '#409eff', is_visible: true }
    ElMessage.success('类别已创建')
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '创建失败')
  }
}

const updateCategoryVisibility = async (cat) => {
  try {
    await noteApi.updateCategory(cat.id, { is_visible: cat.is_visible })
  } catch (error) {
    ElMessage.error('更新失败')
  }
}

const toggleCategoryVisible = async (cat, visible) => {
  if (cat.id) {
    cat.is_visible = visible
    await updateCategoryVisibility(cat)
  } else {
    // 默认类别，存储在本地
    cat.is_visible = visible
    localStorage.setItem(`category_visible_${cat.name}`, visible)
  }
}

const deleteCategoryItem = async (cat) => {
  try {
    await ElMessageBox.confirm(`确定删除类别"${cat.name}"吗？该类别下的笔记将移动到"通用"分类`, '确认', {
      type: 'warning'
    })
    await noteApi.deleteCategory(cat.id)
    customCategories.value = customCategories.value.filter(c => c.id !== cat.id)
    ElMessage.success('已删除')
    fetchNotes()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 标签管理
const addTag = async () => {
  if (!newTag.value.name.trim()) {
    ElMessage.warning('请输入标签名称')
    return
  }
  try {
    const response = await noteApi.createTag(newTag.value)
    tags.value.push(response)
    newTag.value = { name: '', color: '#909399' }
    showTagDialog.value = false
    ElMessage.success('标签已创建')
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '创建失败')
  }
}

// 快速添加标签（在笔记界面直接创建并添加）
const quickAddTag = async () => {
  if (!quickNewTag.value.name.trim()) {
    ElMessage.warning('请输入标签名称')
    return
  }
  if (!selectedNote.value?.id) {
    ElMessage.warning('请先保存笔记')
    return
  }
  
  try {
    // 检查标签是否已存在
    const existingTag = tags.value.find(
      t => t.name.toLowerCase() === quickNewTag.value.name.trim().toLowerCase()
    )
    
    let tagId
    if (existingTag) {
      // 如果标签已存在，直接使用
      tagId = existingTag.id
    } else {
      // 如果不存在，先创建标签
      const response = await noteApi.createTag({
        name: quickNewTag.value.name.trim(),
        color: quickNewTag.value.color
      })
      tags.value.push(response)
      tagId = response.id
    }
    
    // 检查该标签是否已添加到当前笔记
    const alreadyAdded = selectedNoteTags.value.some(t => t.id === tagId)
    if (alreadyAdded) {
      ElMessage.info('该标签已添加到此笔记')
      quickNewTag.value = { name: '', color: '#909399' }
      return
    }
    
    // 添加标签到笔记
    await noteApi.addTagToNote(selectedNote.value.id, tagId)
    await fetchSelectedNoteTags()
    
    // 更新笔记列表中的标签
    const note = notes.value.find(n => n.id === selectedNote.value.id)
    if (note) {
      note.tagList = [...selectedNoteTags.value]
    }
    
    await fetchTags()
    quickNewTag.value = { name: '', color: '#909399' }
    ElMessage.success(existingTag ? '标签已添加' : '标签已创建并添加')
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '操作失败')
  }
}

const addTagToNote = async (tagId) => {
  if (!selectedNote.value?.id) return
  try {
    await noteApi.addTagToNote(selectedNote.value.id, tagId)
    await fetchSelectedNoteTags()
    // 更新笔记列表中的标签
    const note = notes.value.find(n => n.id === selectedNote.value.id)
    if (note) {
      note.tagList = [...selectedNoteTags.value]
    }
    fetchTags()
    ElMessage.success('标签已添加')
  } catch (error) {
    ElMessage.error('添加失败')
  }
}

const removeTagFromNote = async (tagId) => {
  if (!selectedNote.value?.id) return
  try {
    await noteApi.removeTagFromNote(selectedNote.value.id, tagId)
    await fetchSelectedNoteTags()
    const note = notes.value.find(n => n.id === selectedNote.value.id)
    if (note) {
      note.tagList = [...selectedNoteTags.value]
    }
    fetchTags()
    ElMessage.success('标签已移除')
  } catch (error) {
    ElMessage.error('移除失败')
  }
}

// 学习计时器
const startTime = ref(null)
let durationInterval = null

// 记录学习时长
const recordStudyDuration = async () => {
  if (!startTime.value) return
  
  const endTime = Date.now()
  const durationMinutes = Math.round((endTime - startTime.value) / 60000)
  
  if (durationMinutes >= 1) {
    try {
      await learningApi.recordDuration(durationMinutes)
      console.log(`已记录学习时长: ${durationMinutes} 分钟`)
    } catch (error) {
      console.error('记录学习时长失败', error)
    }
  }
  
  startTime.value = Date.now() // 重置开始时间
}

// 初始化
onMounted(() => {
  // 恢复默认类别的可见性设置
  defaultCategories.forEach(cat => {
    const stored = localStorage.getItem(`category_visible_${cat.name}`)
    if (stored !== null) {
      cat.is_visible = stored === 'true'
    }
  })
  
  fetchNotes()
  fetchCategories()
  fetchTags()
  
  // 开始计时
  startTime.value = Date.now()
  // 每1分钟自动保存一次学习时长
  durationInterval = setInterval(recordStudyDuration, 60 * 1000)
})

onUnmounted(() => {
  // 组件卸载时记录时长
  recordStudyDuration()
  if (durationInterval) {
    clearInterval(durationInterval)
  }
})
</script>

<style scoped>
.notes-page {
  padding: 20px;
  height: 100%;
  display: flex;
  flex-direction: column;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-header h2 {
  margin: 0;
  font-size: 24px;
}

.header-actions {
  display: flex;
  gap: 10px;
}

/* 统计卡片 */
.stats-cards {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.stat-card {
  background: white;
  border-radius: 12px;
  padding: 16px 24px;
  min-width: 120px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
  cursor: pointer;
  transition: all 0.3s;
  border: 2px solid transparent;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.stat-card.active {
  border-color: #409eff;
}

.stat-card.starred {
  background: linear-gradient(135deg, #fff7e6 0%, #ffe7ba 100%);
}

.stat-number {
  font-size: 28px;
  font-weight: bold;
  color: #333;
}

.stat-label {
  font-size: 13px;
  color: #666;
  margin-top: 4px;
}

/* 筛选栏 */
.filter-bar {
  display: flex;
  gap: 16px;
  align-items: center;
  margin-bottom: 20px;
  padding: 16px;
  background: white;
  border-radius: 8px;
}

/* Splitpanes */
.notes-splitpanes {
  flex: 1;
  border-radius: 8px;
  overflow: hidden;
  background: white;
}

/* 左侧面板 */
.left-panel {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: #fafafa;
}

/* 笔记列表 */
.notes-list {
  flex: 1;
  overflow-y: auto;
  padding: 12px;
}

.note-item {
  background: white;
  border-radius: 8px;
  padding: 12px;
  margin-bottom: 10px;
  cursor: pointer;
  transition: all 0.2s;
  border: 2px solid transparent;
}

.note-item:hover {
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

.note-item.active {
  border-color: #409eff;
  background: #ecf5ff;
}

.note-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.note-category {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 4px;
  color: white;
}

.star-icon {
  cursor: pointer;
  color: #ccc;
  transition: color 0.2s;
}

.star-icon:hover, .star-icon.starred {
  color: #fadb14;
}

.note-title {
  margin: 0 0 8px 0;
  font-size: 15px;
  font-weight: 500;
  color: #333;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}

.note-preview {
  margin: 0;
  font-size: 13px;
  color: #999;
  line-height: 1.5;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.note-tags {
  display: flex;
  gap: 4px;
  flex-wrap: wrap;
  margin-top: 8px;
}

.mini-tag {
  font-size: 10px;
  padding: 2px 6px;
  border-radius: 3px;
  color: white;
}

.more-tags {
  font-size: 10px;
  color: #999;
}

.note-meta {
  margin-top: 8px;
  font-size: 12px;
  color: #bbb;
}

/* 标签区域 */
.tags-section {
  border-top: 1px solid #e0e0e0;
  padding: 12px;
  max-height: 200px;
  overflow-y: auto;
}

.tags-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
  font-size: 14px;
  font-weight: 500;
}

.tags-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.tag-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 6px 10px;
  border-radius: 6px;
  cursor: pointer;
  transition: background 0.2s;
  position: relative;
}

.tag-item:hover {
  background: #e8e8e8;
}

.tag-item:hover .tag-delete {
  opacity: 1;
}

.tag-item.active {
  background: #ecf5ff;
}

.tag-item.clear-filter {
  color: #409eff;
  font-size: 12px;
  justify-content: center;
  border: 1px dashed #409eff;
  background: #f5f9ff;
}

.tag-item.clear-filter:hover {
  background: #ecf5ff;
}

.tag-delete {
  opacity: 0;
  color: #999;
  font-size: 12px;
  transition: opacity 0.2s, color 0.2s;
  margin-left: auto;
}

.tag-delete:hover {
  color: #f56c6c;
}

.tag-color {
  width: 12px;
  height: 12px;
  border-radius: 3px;
}

.tag-name {
  flex: 1;
  font-size: 13px;
}

.tag-count {
  font-size: 12px;
  color: #999;
}

.no-tags {
  font-size: 12px;
  color: #999;
  text-align: center;
  padding: 10px;
}

/* 笔记详情 */
.note-detail {
  height: 100%;
  display: flex;
  flex-direction: column;
  overflow: hidden;
}

.no-selection {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 查看模式 */
.view-mode {
  height: 100%;
  display: flex;
  flex-direction: column;
  padding: 20px;
}

.detail-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  margin-bottom: 12px;
}

.title-section {
  display: flex;
  align-items: center;
  gap: 12px;
}

.title-section h3 {
  margin: 0;
  font-size: 20px;
}

.category-tag {
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 4px;
  color: white;
}

.detail-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  margin-bottom: 12px;
}

.detail-tag {
  display: inline-flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
  padding: 4px 10px;
  border-radius: 4px;
  color: white;
}

.remove-tag {
  cursor: pointer;
  font-size: 12px;
}

.remove-tag:hover {
  transform: scale(1.2);
}

.tag-selector {
  max-height: 300px;
  overflow-y: auto;
}

.new-tag-input {
  margin-bottom: 10px;
}

.tag-input-row {
  display: flex;
  align-items: center;
  gap: 8px;
}

.tag-input-row :deep(.el-color-picker__trigger) {
  width: 28px;
  height: 28px;
  padding: 2px;
}

.tag-selector :deep(.el-divider) {
  margin: 8px 0;
}

.tag-selector :deep(.el-divider__text) {
  font-size: 12px;
  color: #999;
}

.tag-option {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 8px;
  cursor: pointer;
  border-radius: 4px;
}

.tag-option:hover {
  background: #f5f5f5;
}

.detail-meta {
  font-size: 13px;
  color: #999;
  margin-bottom: 20px;
  display: flex;
  gap: 20px;
}

.detail-content {
  flex: 1;
  overflow-y: auto;
  padding-right: 10px;
}

/* 编辑模式 */
.edit-mode {
  height: 100%;
  display: flex;
  flex-direction: column;
  padding: 16px;
}

.edit-header {
  display: flex;
  gap: 8px;
  align-items: center;
  margin-bottom: 16px;
  flex-wrap: nowrap;
}

.edit-header .title-input {
  flex: 1;
  min-width: 150px;
  max-width: 300px;
}

.edit-header .category-select {
  width: 120px;
  flex-shrink: 0;
}

.edit-actions {
  margin-left: auto;
  display: flex;
  gap: 6px;
  flex-shrink: 0;
}

.editor-splitpanes {
  flex: 1;
  border: 1px solid #ddd;
  border-radius: 8px;
  overflow: hidden;
}

.editor-splitpanes.preview-hidden {
  border: none;
}

.editor-container {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.editor-container :deep(.el-textarea) {
  height: 100%;
}

.editor-container :deep(.el-textarea__inner) {
  height: 100% !important;
  font-family: 'Monaco', 'Menlo', monospace;
  font-size: 14px;
  line-height: 1.6;
  border: none;
  border-radius: 0;
  resize: none;
}

.preview-container {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: #fafafa;
}

.preview-label {
  padding: 8px 16px;
  font-size: 12px;
  color: #999;
  background: #f0f0f0;
  border-bottom: 1px solid #e0e0e0;
}

.preview-content {
  flex: 1;
  padding: 16px;
  overflow-y: auto;
}

/* 类别管理 */
.category-manager {
  max-height: 400px;
}

.category-form {
  display: flex;
  gap: 10px;
  align-items: center;
  margin-bottom: 20px;
  flex-wrap: wrap;
}

.category-list {
  max-height: 300px;
  overflow-y: auto;
}

.category-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 10px;
  border-bottom: 1px solid #eee;
}

.cat-icon {
  font-size: 18px;
}

.cat-name {
  flex: 1;
  font-weight: 500;
}

.cat-count {
  font-size: 12px;
  color: #999;
}

/* 卡片设置 */
.card-settings {
  max-height: 300px;
  overflow-y: auto;
}

.setting-item {
  padding: 8px 0;
}

/* Markdown 样式 */
.markdown-body {
  font-size: 15px;
  line-height: 1.8;
  color: #333;
}

.markdown-body :deep(h1),
.markdown-body :deep(h2),
.markdown-body :deep(h3) {
  margin-top: 24px;
  margin-bottom: 16px;
  font-weight: 600;
}

.markdown-body :deep(h1) {
  font-size: 24px;
  border-bottom: 1px solid #eee;
  padding-bottom: 8px;
}

.markdown-body :deep(h2) {
  font-size: 20px;
}

.markdown-body :deep(h3) {
  font-size: 16px;
}

.markdown-body :deep(p) {
  margin-bottom: 16px;
}

.markdown-body :deep(ul),
.markdown-body :deep(ol) {
  padding-left: 24px;
  margin-bottom: 16px;
}

.markdown-body :deep(li) {
  margin-bottom: 8px;
}

.markdown-body :deep(code) {
  background: #f5f5f5;
  padding: 2px 6px;
  border-radius: 4px;
  font-family: 'Monaco', 'Menlo', monospace;
  font-size: 13px;
}

.markdown-body :deep(pre) {
  background: #f5f5f5;
  padding: 16px;
  border-radius: 8px;
  overflow-x: auto;
  margin-bottom: 16px;
}

.markdown-body :deep(pre code) {
  background: none;
  padding: 0;
}

.markdown-body :deep(blockquote) {
  border-left: 4px solid #ddd;
  padding-left: 16px;
  margin: 16px 0;
  color: #666;
}

/* Splitpanes 主题 */
.notes-splitpanes :deep(.splitpanes__splitter) {
  background: #e0e0e0;
  position: relative;
}

.notes-splitpanes :deep(.splitpanes__splitter:before) {
  content: '';
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  width: 4px;
  height: 30px;
  background: #ccc;
  border-radius: 2px;
}

.notes-splitpanes :deep(.splitpanes__splitter:hover) {
  background: #d0d0d0;
}

.editor-splitpanes :deep(.splitpanes__splitter) {
  background: #e8e8e8;
  width: 6px;
}

.editor-splitpanes :deep(.splitpanes__splitter:hover) {
  background: #d0d0d0;
}

/* 全屏弹窗样式 */
.fullscreen-dialog :deep(.el-dialog__body) {
  height: calc(100vh - 160px);
  padding: 20px 30px;
  overflow: hidden;
}

.fullscreen-view {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.fullscreen-top-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  padding-bottom: 16px;
  border-bottom: 1px solid #eee;
}

.fullscreen-top-actions {
  display: flex;
  gap: 10px;
}

.fullscreen-header {
  display: flex;
  align-items: center;
  gap: 16px;
}

.fullscreen-header h2 {
  margin: 0;
  font-size: 28px;
}

.fullscreen-meta {
  font-size: 14px;
  color: #999;
  margin-bottom: 20px;
  display: flex;
  gap: 24px;
}

.fullscreen-content {
  flex: 1;
  overflow-y: auto;
  padding-right: 20px;
}

.fullscreen-edit {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.fullscreen-edit-header {
  display: flex;
  gap: 12px;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 16px;
  border-bottom: 1px solid #eee;
}

.fullscreen-edit-actions {
  margin-left: auto;
  display: flex;
  gap: 10px;
}

.fullscreen-splitpanes {
  flex: 1;
  border: 1px solid #ddd;
  border-radius: 8px;
  overflow: hidden;
}

.fullscreen-editor {
  height: 100%;
  display: flex;
  flex-direction: column;
}

.fullscreen-textarea {
  height: 100% !important;
}

.fullscreen-textarea :deep(.el-textarea__inner) {
  height: 100% !important;
  font-family: 'Monaco', 'Menlo', 'Consolas', monospace;
  font-size: 15px;
  line-height: 1.8;
  border: none;
  border-radius: 0;
  resize: none;
  padding: 20px;
}

.fullscreen-preview {
  height: 100%;
  display: flex;
  flex-direction: column;
  background: #fafafa;
}

.fullscreen-splitpanes :deep(.splitpanes__splitter) {
  background: #e0e0e0;
  width: 8px;
}

.fullscreen-splitpanes :deep(.splitpanes__splitter:hover) {
  background: #d0d0d0;
}
</style>
