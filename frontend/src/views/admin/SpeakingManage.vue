<template>
  <div class="speaking-management">
    <!-- 统计卡片 -->
    <div class="stats-cards">
      <div class="stat-card">
        <div class="stat-icon primary">
          <el-icon><Microphone /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.totalScenarios }}</div>
          <div class="stat-label">口语场景</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon success">
          <el-icon><ChatLineRound /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.totalSentences }}</div>
          <div class="stat-label">练习句子</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon warning">
          <el-icon><TrendCharts /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.practiceCount }}</div>
          <div class="stat-label">练习次数</div>
        </div>
      </div>
    </div>

    <!-- Tab切换 -->
    <el-tabs v-model="activeTab" class="content-tabs">
      <!-- 场景管理 -->
      <el-tab-pane label="口语场景" name="scenarios">
        <div class="tab-header">
          <el-input
            v-model="scenarioSearch"
            placeholder="搜索场景..."
            clearable
            style="width: 250px"
            @clear="fetchScenarios"
            @keyup.enter="fetchScenarios"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
          <el-button type="primary" @click="openScenarioDialog('add')">
            <el-icon><Plus /></el-icon>
            添加场景
          </el-button>
        </div>

        <el-table :data="scenarios" v-loading="scenariosLoading" stripe>
          <el-table-column prop="id" label="ID" width="70" />
          <el-table-column prop="name" label="场景名称" min-width="180">
            <template #default="{ row }">
              <div class="name-cell">
                <span class="icon">{{ row.icon || '🎤' }}</span>
                <span>{{ row.name }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="description" label="描述" min-width="200" show-overflow-tooltip />
          <el-table-column prop="level" label="难度" width="100" align="center">
            <template #default="{ row }">
              <el-tag :type="getLevelType(row.level)" size="small">
                {{ getLevelText(row.level) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="sentence_count" label="句子数" width="90" align="center">
            <template #default="{ row }">
              <el-tag type="info" size="small">{{ row.sentence_count || 0 }}</el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="is_active" label="状态" width="80" align="center">
            <template #default="{ row }">
              <el-switch 
                v-model="row.is_active" 
                @change="toggleScenarioStatus(row)"
                size="small"
              />
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200" fixed="right">
            <template #default="{ row }">
              <el-button text type="primary" size="small" @click="manageSentences(row)">
                <el-icon><List /></el-icon>
                句子
              </el-button>
              <el-button text type="primary" size="small" @click="openScenarioDialog('edit', row)">
                <el-icon><Edit /></el-icon>
                编辑
              </el-button>
              <el-button text type="danger" size="small" @click="deleteScenario(row)">
                <el-icon><Delete /></el-icon>
              </el-button>
            </template>
          </el-table-column>
        </el-table>

        <div class="pagination-wrapper">
          <el-pagination
            v-model:current-page="scenarioPagination.page"
            v-model:page-size="scenarioPagination.pageSize"
            :total="scenarioPagination.total"
            :page-sizes="[10, 20, 50]"
            layout="total, sizes, prev, pager, next"
            @size-change="fetchScenarios"
            @current-change="fetchScenarios"
          />
        </div>
      </el-tab-pane>

      <!-- 句子管理 -->
      <el-tab-pane label="练习句子" name="sentences">
        <div class="tab-header">
          <div class="left-filters">
            <el-select 
              v-model="sentenceScenarioFilter" 
              placeholder="选择场景" 
              clearable 
              style="width: 180px"
              @change="fetchSentences"
            >
              <el-option 
                v-for="s in allScenarios" 
                :key="s.id" 
                :label="s.name" 
                :value="s.id" 
              />
            </el-select>
            <el-select 
              v-model="sentenceLevelFilter" 
              placeholder="难度" 
              clearable 
              style="width: 120px"
              @change="fetchSentences"
            >
              <el-option label="初级" value="beginner" />
              <el-option label="中级" value="intermediate" />
              <el-option label="高级" value="advanced" />
            </el-select>
          </div>
          <el-button type="primary" @click="openSentenceDialog('add')">
            <el-icon><Plus /></el-icon>
            添加句子
          </el-button>
        </div>

        <el-table :data="sentences" v-loading="sentencesLoading" stripe>
          <el-table-column prop="id" label="ID" width="70" />
          <el-table-column prop="english_text" label="英文" min-width="250">
            <template #default="{ row }">
              <div class="sentence-text">{{ row.english_text }}</div>
            </template>
          </el-table-column>
          <el-table-column prop="chinese_text" label="中文翻译" min-width="200">
            <template #default="{ row }">
              <span class="chinese-text">{{ row.chinese_text }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="scenario_name" label="所属场景" width="140" />
          <el-table-column prop="level" label="难度" width="90" align="center">
            <template #default="{ row }">
              <el-tag :type="getLevelType(row.level)" size="small">
                {{ getLevelText(row.level) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="is_active" label="状态" width="80" align="center">
            <template #default="{ row }">
              <el-switch 
                v-model="row.is_active" 
                @change="toggleSentenceStatus(row)"
                size="small"
              />
            </template>
          </el-table-column>
          <el-table-column label="操作" width="150" fixed="right">
            <template #default="{ row }">
              <el-button text type="primary" size="small" @click="openSentenceDialog('edit', row)">
                <el-icon><Edit /></el-icon>
                编辑
              </el-button>
              <el-button text type="danger" size="small" @click="deleteSentence(row)">
                <el-icon><Delete /></el-icon>
              </el-button>
            </template>
          </el-table-column>
        </el-table>

        <div class="pagination-wrapper">
          <el-pagination
            v-model:current-page="sentencePagination.page"
            v-model:page-size="sentencePagination.pageSize"
            :total="sentencePagination.total"
            :page-sizes="[10, 20, 50]"
            layout="total, sizes, prev, pager, next"
            @size-change="fetchSentences"
            @current-change="fetchSentences"
          />
        </div>
      </el-tab-pane>
    </el-tabs>

    <!-- 场景弹窗 -->
    <el-dialog
      v-model="scenarioDialogVisible"
      :title="scenarioDialogMode === 'add' ? '添加口语场景' : '编辑口语场景'"
      width="550px"
      :close-on-click-modal="false"
    >
      <el-form :model="scenarioForm" :rules="scenarioRules" ref="scenarioFormRef" label-width="100px">
        <el-form-item label="场景名称" prop="name">
          <el-input v-model="scenarioForm.name" placeholder="如：餐厅点餐、机场出行" />
        </el-form-item>
        
        <el-form-item label="图标">
          <div class="icon-picker">
            <span 
              v-for="icon in iconOptions" 
              :key="icon"
              :class="['icon-option', { active: scenarioForm.icon === icon }]"
              @click="scenarioForm.icon = icon"
            >
              {{ icon }}
            </span>
          </div>
        </el-form-item>

        <el-form-item label="描述" prop="description">
          <el-input 
            v-model="scenarioForm.description" 
            type="textarea" 
            :rows="3"
            placeholder="请输入场景描述"
          />
        </el-form-item>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="难度" prop="level">
              <el-select v-model="scenarioForm.level" placeholder="选择难度" style="width: 100%">
                <el-option label="初级" value="beginner" />
                <el-option label="中级" value="intermediate" />
                <el-option label="高级" value="advanced" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="状态">
              <el-switch v-model="scenarioForm.is_active" active-text="启用" inactive-text="禁用" />
            </el-form-item>
          </el-col>
        </el-row>
      </el-form>

      <template #footer>
        <el-button @click="scenarioDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitScenarioForm" :loading="submitting">
          {{ scenarioDialogMode === 'add' ? '添加' : '保存' }}
        </el-button>
      </template>
    </el-dialog>

    <!-- 句子弹窗 -->
    <el-dialog
      v-model="sentenceDialogVisible"
      :title="sentenceDialogMode === 'add' ? '添加练习句子' : '编辑练习句子'"
      width="600px"
      :close-on-click-modal="false"
    >
      <el-form :model="sentenceForm" :rules="sentenceRules" ref="sentenceFormRef" label-width="100px">
        <el-form-item label="所属场景" prop="scenario_id">
          <el-select v-model="sentenceForm.scenario_id" placeholder="选择场景" style="width: 100%">
            <el-option 
              v-for="s in allScenarios" 
              :key="s.id" 
              :label="s.name" 
              :value="s.id" 
            />
          </el-select>
        </el-form-item>

        <el-form-item label="英文句子" prop="english_text">
          <el-input 
            v-model="sentenceForm.english_text" 
            type="textarea" 
            :rows="2"
            placeholder="请输入英文句子"
          />
        </el-form-item>

        <el-form-item label="中文翻译" prop="chinese_text">
          <el-input 
            v-model="sentenceForm.chinese_text" 
            type="textarea" 
            :rows="2"
            placeholder="请输入中文翻译"
          />
        </el-form-item>

        <el-form-item label="音标">
          <el-input v-model="sentenceForm.phonetic" placeholder="可选，如：/həˈloʊ/" />
        </el-form-item>

        <el-form-item label="音频URL">
          <el-input v-model="sentenceForm.audio_url" placeholder="可选，音频文件URL" />
        </el-form-item>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="难度" prop="level">
              <el-select v-model="sentenceForm.level" placeholder="选择难度" style="width: 100%">
                <el-option label="初级" value="beginner" />
                <el-option label="中级" value="intermediate" />
                <el-option label="高级" value="advanced" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="排序">
              <el-input-number v-model="sentenceForm.order_num" :min="0" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="状态">
          <el-switch v-model="sentenceForm.is_active" active-text="启用" inactive-text="禁用" />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="sentenceDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitSentenceForm" :loading="submitting">
          {{ sentenceDialogMode === 'add' ? '添加' : '保存' }}
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, watch } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Microphone, ChatLineRound, TrendCharts, Search, Plus, Edit, Delete, List
} from '@element-plus/icons-vue'
import request from '@/api/request'

// 统计数据
const stats = ref({
  totalScenarios: 0,
  totalSentences: 0,
  practiceCount: 0
})

// Tab
const activeTab = ref('scenarios')

// 场景数据
const scenarios = ref([])
const allScenarios = ref([])
const scenariosLoading = ref(false)
const scenarioSearch = ref('')
const scenarioPagination = reactive({
  page: 1,
  pageSize: 10,
  total: 0
})

// 句子数据
const sentences = ref([])
const sentencesLoading = ref(false)
const sentenceScenarioFilter = ref('')
const sentenceLevelFilter = ref('')
const sentencePagination = reactive({
  page: 1,
  pageSize: 10,
  total: 0
})

// 弹窗状态
const scenarioDialogVisible = ref(false)
const scenarioDialogMode = ref('add')
const sentenceDialogVisible = ref(false)
const sentenceDialogMode = ref('add')
const submitting = ref(false)

// 表单引用
const scenarioFormRef = ref(null)
const sentenceFormRef = ref(null)

// 图标选项
const iconOptions = ['🎤', '🍽️', '✈️', '🏨', '🛒', '💼', '🏥', '🎬', '📚', '🎵', '🏃', '💬']

// 场景表单
const getEmptyScenarioForm = () => ({
  name: '',
  icon: '🎤',
  description: '',
  level: 'intermediate',
  is_active: true
})

const scenarioForm = ref(getEmptyScenarioForm())

const scenarioRules = {
  name: [{ required: true, message: '请输入场景名称', trigger: 'blur' }],
  description: [{ required: true, message: '请输入场景描述', trigger: 'blur' }],
  level: [{ required: true, message: '请选择难度', trigger: 'change' }]
}

// 句子表单
const getEmptySentenceForm = () => ({
  scenario_id: null,
  english_text: '',
  chinese_text: '',
  phonetic: '',
  audio_url: '',
  level: 'intermediate',
  order_num: 0,
  is_active: true
})

const sentenceForm = ref(getEmptySentenceForm())

const sentenceRules = {
  scenario_id: [{ required: true, message: '请选择场景', trigger: 'change' }],
  english_text: [{ required: true, message: '请输入英文句子', trigger: 'blur' }],
  chinese_text: [{ required: true, message: '请输入中文翻译', trigger: 'blur' }],
  level: [{ required: true, message: '请选择难度', trigger: 'change' }]
}

// 获取所有场景（用于下拉选择）
const fetchAllScenarios = async () => {
  try {
    const res = await request.get('/admin/english/speaking/scenarios', {
      params: { limit: 100 }
    })
    allScenarios.value = res.items || []
  } catch (error) {
    console.error('获取场景列表失败:', error)
  }
}

// 获取场景列表
const fetchScenarios = async () => {
  scenariosLoading.value = true
  try {
    const params = {
      skip: (scenarioPagination.page - 1) * scenarioPagination.pageSize,
      limit: scenarioPagination.pageSize
    }
    if (scenarioSearch.value) params.search = scenarioSearch.value
    
    const res = await request.get('/admin/english/speaking/scenarios', { params })
    scenarios.value = res.items || []
    scenarioPagination.total = res.total || 0
    
    stats.value.totalScenarios = res.total || 0
  } catch (error) {
    console.error('获取场景失败:', error)
    ElMessage.error('获取数据失败')
  } finally {
    scenariosLoading.value = false
  }
}

// 获取句子列表
const fetchSentences = async () => {
  sentencesLoading.value = true
  try {
    const params = {
      skip: (sentencePagination.page - 1) * sentencePagination.pageSize,
      limit: sentencePagination.pageSize
    }
    if (sentenceScenarioFilter.value) params.scenario_id = sentenceScenarioFilter.value
    if (sentenceLevelFilter.value) params.level = sentenceLevelFilter.value
    
    const res = await request.get('/admin/english/speaking/sentences', { params })
    sentences.value = res.items || []
    sentencePagination.total = res.total || 0
    
    stats.value.totalSentences = res.total || 0
  } catch (error) {
    console.error('获取句子失败:', error)
    ElMessage.error('获取数据失败')
  } finally {
    sentencesLoading.value = false
  }
}

// 打开场景弹窗
const openScenarioDialog = (mode, row = null) => {
  scenarioDialogMode.value = mode
  if (mode === 'edit' && row) {
    scenarioForm.value = { ...row }
  } else {
    scenarioForm.value = getEmptyScenarioForm()
  }
  scenarioDialogVisible.value = true
}

// 提交场景表单
const submitScenarioForm = async () => {
  const valid = await scenarioFormRef.value?.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    if (scenarioDialogMode.value === 'add') {
      await request.post('/admin/english/speaking/scenarios', scenarioForm.value)
      ElMessage.success('添加成功')
    } else {
      await request.put(`/admin/english/speaking/scenarios/${scenarioForm.value.id}`, scenarioForm.value)
      ElMessage.success('更新成功')
    }
    scenarioDialogVisible.value = false
    fetchScenarios()
    fetchAllScenarios()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '保存失败')
  } finally {
    submitting.value = false
  }
}

// 切换场景状态
const toggleScenarioStatus = async (row) => {
  try {
    await request.patch(`/admin/english/speaking/scenarios/${row.id}/status`, {
      is_active: row.is_active
    })
    ElMessage.success(row.is_active ? '已启用' : '已禁用')
  } catch (error) {
    row.is_active = !row.is_active
    ElMessage.error('操作失败')
  }
}

// 删除场景
const deleteScenario = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要删除场景"${row.name}"及其所有句子吗？`, '删除确认', {
      type: 'warning'
    })
    await request.delete(`/admin/english/speaking/scenarios/${row.id}`)
    ElMessage.success('删除成功')
    fetchScenarios()
    fetchAllScenarios()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 管理场景句子
const manageSentences = (row) => {
  sentenceScenarioFilter.value = row.id
  activeTab.value = 'sentences'
  fetchSentences()
}

// 打开句子弹窗
const openSentenceDialog = (mode, row = null) => {
  sentenceDialogMode.value = mode
  if (mode === 'edit' && row) {
    sentenceForm.value = { ...row }
  } else {
    sentenceForm.value = getEmptySentenceForm()
    // 如果有场景筛选，自动填入
    if (sentenceScenarioFilter.value) {
      sentenceForm.value.scenario_id = sentenceScenarioFilter.value
    }
  }
  sentenceDialogVisible.value = true
}

// 提交句子表单
const submitSentenceForm = async () => {
  const valid = await sentenceFormRef.value?.validate().catch(() => false)
  if (!valid) return

  submitting.value = true
  try {
    if (sentenceDialogMode.value === 'add') {
      await request.post('/admin/english/speaking/sentences', sentenceForm.value)
      ElMessage.success('添加成功')
    } else {
      await request.put(`/admin/english/speaking/sentences/${sentenceForm.value.id}`, sentenceForm.value)
      ElMessage.success('更新成功')
    }
    sentenceDialogVisible.value = false
    fetchSentences()
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '保存失败')
  } finally {
    submitting.value = false
  }
}

// 切换句子状态
const toggleSentenceStatus = async (row) => {
  try {
    await request.patch(`/admin/english/speaking/sentences/${row.id}/status`, {
      is_active: row.is_active
    })
    ElMessage.success(row.is_active ? '已启用' : '已禁用')
  } catch (error) {
    row.is_active = !row.is_active
    ElMessage.error('操作失败')
  }
}

// 删除句子
const deleteSentence = async (row) => {
  try {
    await ElMessageBox.confirm(`确定要删除这个句子吗？`, '删除确认', {
      type: 'warning'
    })
    await request.delete(`/admin/english/speaking/sentences/${row.id}`)
    ElMessage.success('删除成功')
    fetchSentences()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

// 工具函数
const getLevelType = (level) => {
  const map = { beginner: 'success', intermediate: 'warning', advanced: 'danger' }
  return map[level] || 'info'
}

const getLevelText = (level) => {
  const map = { beginner: '初级', intermediate: '中级', advanced: '高级' }
  return map[level] || level
}

// Tab切换时加载数据
watch(activeTab, (val) => {
  if (val === 'sentences' && sentences.value.length === 0) {
    fetchSentences()
  }
})

onMounted(() => {
  fetchScenarios()
  fetchAllScenarios()
})
</script>

<style scoped>
.speaking-management {
  padding: 20px;
}

.stats-cards {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
  margin-bottom: 24px;
}

.stat-card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

.stat-icon {
  width: 56px;
  height: 56px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 24px;
}

.stat-icon.primary {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  color: white;
}

.stat-icon.success {
  background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%);
  color: white;
}

.stat-icon.warning {
  background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
  color: white;
}

.stat-value {
  font-size: 28px;
  font-weight: 600;
  color: #303133;
}

.stat-label {
  font-size: 14px;
  color: #909399;
  margin-top: 4px;
}

.content-tabs {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

.tab-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.tab-header .left-filters {
  display: flex;
  gap: 12px;
}

.name-cell {
  display: flex;
  align-items: center;
  gap: 8px;
}

.name-cell .icon {
  font-size: 20px;
}

.sentence-text {
  color: #303133;
  font-weight: 500;
}

.chinese-text {
  color: #909399;
}

.pagination-wrapper {
  margin-top: 20px;
  display: flex;
  justify-content: flex-end;
}

.icon-picker {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.icon-option {
  width: 40px;
  height: 40px;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  border: 2px solid #ebeef5;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.2s;
}

.icon-option:hover {
  border-color: #667eea;
  background: #f5f7fa;
}

.icon-option.active {
  border-color: #667eea;
  background: #667eea20;
}

:deep(.el-tabs__item) {
  font-size: 15px;
}

:deep(.el-table) {
  border-radius: 8px;
  overflow: hidden;
}
</style>
