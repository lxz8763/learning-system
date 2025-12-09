<template>
  <div class="games-manage">
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stats-cards">
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-icon" style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%)">
              <el-icon size="24"><MagicStick /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.total_games }}</div>
              <div class="stat-label">游戏总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-icon" style="background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%)">
              <el-icon size="24"><User /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.total_players }}</div>
              <div class="stat-label">活跃玩家</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-icon" style="background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)">
              <el-icon size="24"><TrophyBase /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.total_records }}</div>
              <div class="stat-label">游戏记录</div>
            </div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover">
          <div class="stat-card">
            <div class="stat-icon" style="background: linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)">
              <el-icon size="24"><Medal /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.total_achievements }}</div>
              <div class="stat-label">成就总数</div>
            </div>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <!-- 游戏列表 -->
    <el-card shadow="never" class="main-card">
      <template #header>
        <div class="card-header">
          <span>游戏列表</span>
          <el-button type="primary" @click="showAddDialog = true">
            <el-icon><Plus /></el-icon>
            添加游戏
          </el-button>
        </div>
      </template>

      <el-table :data="games" v-loading="loading" stripe>
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column label="图标" width="100" align="center">
          <template #default="{ row }">
            <div class="game-icon">{{ row.icon }}</div>
          </template>
        </el-table-column>
        <el-table-column prop="name" label="游戏名称" width="150" />
        <el-table-column prop="slug" label="路由标识" width="150" />
        <el-table-column prop="category" label="分类" width="120">
          <template #default="{ row }">
            <el-tag :type="getCategoryType(row.category)" size="small">
              {{ getCategoryName(row.category) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="difficulty" label="难度" width="120">
          <template #default="{ row }">
            <el-rate v-model="row.difficulty" disabled show-score text-color="#ff9900" />
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" show-overflow-tooltip />
        <el-table-column label="统计" width="200">
          <template #default="{ row }">
            <div class="game-stats">
              <el-tag size="small">{{ row.total_plays || 0 }}次游玩</el-tag>
              <el-tag size="small" type="success">{{ row.total_players || 0 }}玩家</el-tag>
            </div>
          </template>
        </el-table-column>
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-switch 
              v-model="row.is_active" 
              @change="toggleGameStatus(row)"
              active-text="启用"
              inactive-text="禁用"
            />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="viewRecords(row)">游戏记录</el-button>
            <el-button size="small" type="primary" @click="editGame(row)">编辑</el-button>
            <el-button size="small" type="danger" @click="deleteGame(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>

    <!-- 添加/编辑游戏对话框 -->
    <el-dialog 
      v-model="showAddDialog" 
      :title="editingGame ? '编辑游戏' : '添加游戏'"
      width="600px"
    >
      <el-form :model="gameForm" :rules="gameRules" ref="gameFormRef" label-width="100px">
        <el-form-item label="游戏名称" prop="name">
          <el-input v-model="gameForm.name" placeholder="请输入游戏名称" />
        </el-form-item>
        <el-form-item label="路由标识" prop="slug">
          <el-input v-model="gameForm.slug" placeholder="如: memory-cards" />
        </el-form-item>
        <el-form-item label="图标" prop="icon">
          <el-input v-model="gameForm.icon" placeholder="请输入emoji图标" maxlength="2" />
        </el-form-item>
        <el-form-item label="分类" prop="category">
          <el-select v-model="gameForm.category" placeholder="请选择分类">
            <el-option label="记忆训练" value="memory" />
            <el-option label="注意力训练" value="attention" />
            <el-option label="逻辑推理" value="logic" />
            <el-option label="休闲解压" value="relax" />
          </el-select>
        </el-form-item>
        <el-form-item label="难度" prop="difficulty">
          <el-rate v-model="gameForm.difficulty" show-text />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input 
            v-model="gameForm.description" 
            type="textarea" 
            :rows="3"
            placeholder="请输入游戏描述"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddDialog = false">取消</el-button>
        <el-button type="primary" @click="saveGame">保存</el-button>
      </template>
    </el-dialog>

    <!-- 游戏记录对话框 -->
    <el-dialog v-model="showRecordsDialog" title="游戏记录" width="900px">
      <div class="records-stats">
        <el-statistic title="总游玩次数" :value="selectedGameRecords.total" />
        <el-statistic title="最高分" :value="selectedGameRecords.highest_score" />
        <el-statistic title="平均分" :value="selectedGameRecords.avg_score" :precision="2" />
      </div>
      
      <el-table :data="selectedGameRecords.records" max-height="400" stripe>
        <el-table-column prop="user.username" label="用户" width="120" />
        <el-table-column prop="score" label="得分" width="100" sortable />
        <el-table-column prop="level_reached" label="关卡" width="80" />
        <el-table-column prop="time_spent" label="时长" width="100">
          <template #default="{ row }">
            {{ formatTime(row.time_spent) }}
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="游戏时间" width="160">
          <template #default="{ row }">
            {{ formatDate(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="游戏数据" show-overflow-tooltip>
          <template #default="{ row }">
            {{ JSON.stringify(row.game_data) }}
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="recordsPage"
        :page-size="10"
        :total="selectedGameRecords.total"
        @current-change="loadGameRecords"
        layout="total, prev, pager, next"
        style="margin-top: 20px; justify-content: center"
      />
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { MagicStick, User, TrophyBase, Medal, Plus } from '@element-plus/icons-vue'
import { getGames } from '@/api/games'
import dayjs from 'dayjs'

const loading = ref(false)
const showAddDialog = ref(false)
const showRecordsDialog = ref(false)
const editingGame = ref(null)
const gameFormRef = ref(null)
const recordsPage = ref(1)

const stats = ref({
  total_games: 0,
  total_players: 0,
  total_records: 0,
  total_achievements: 0
})

const games = ref([])

const gameForm = ref({
  name: '',
  slug: '',
  icon: '',
  category: '',
  difficulty: 3,
  description: ''
})

const gameRules = {
  name: [{ required: true, message: '请输入游戏名称', trigger: 'blur' }],
  slug: [{ required: true, message: '请输入路由标识', trigger: 'blur' }],
  icon: [{ required: true, message: '请输入图标', trigger: 'blur' }],
  category: [{ required: true, message: '请选择分类', trigger: 'change' }],
  difficulty: [{ required: true, message: '请选择难度', trigger: 'change' }]
}

const selectedGameRecords = ref({
  records: [],
  total: 0,
  highest_score: 0,
  avg_score: 0
})

const loadStats = async () => {
  // TODO: 调用后端API获取统计数据
  stats.value = {
    total_games: 9,
    total_players: 12,
    total_records: 52,
    total_achievements: 15
  }
}

const loadGames = async () => {
  loading.value = true
  try {
    const res = await getGames()
    games.value = res.games.map(game => ({
      ...game,
      is_active: true,
      total_plays: game.user_stats?.total_plays || 0,
      total_players: 0 // TODO: 需要后端统计
    }))
  } catch (error) {
    ElMessage.error('获取游戏列表失败')
  } finally {
    loading.value = false
  }
}

const getCategoryName = (category) => {
  const map = {
    memory: '记忆训练',
    attention: '注意力训练',
    logic: '逻辑推理',
    relax: '休闲解压'
  }
  return map[category] || category
}

const getCategoryType = (category) => {
  const map = {
    memory: 'primary',
    attention: 'success',
    logic: 'warning',
    relax: 'info'
  }
  return map[category] || ''
}

const toggleGameStatus = async (game) => {
  try {
    // TODO: 调用后端API
    ElMessage.success(`游戏已${game.is_active ? '启用' : '禁用'}`)
  } catch (error) {
    game.is_active = !game.is_active
    ElMessage.error('操作失败')
  }
}

const editGame = (game) => {
  editingGame.value = game
  gameForm.value = { ...game }
  showAddDialog.value = true
}

const deleteGame = async (game) => {
  try {
    await ElMessageBox.confirm(`确定要删除游戏"${game.name}"吗？`, '提示', {
      type: 'warning'
    })
    // TODO: 调用后端API
    ElMessage.success('删除成功')
    loadGames()
  } catch (error) {
    // 用户取消
  }
}

const saveGame = async () => {
  await gameFormRef.value.validate()
  try {
    // TODO: 调用后端API
    ElMessage.success(editingGame.value ? '修改成功' : '添加成功')
    showAddDialog.value = false
    loadGames()
  } catch (error) {
    ElMessage.error('保存失败')
  }
}

const viewRecords = async (game) => {
  showRecordsDialog.value = true
  recordsPage.value = 1
  await loadGameRecords(game.id)
}

const loadGameRecords = async (gameId) => {
  try {
    // TODO: 调用后端API
    selectedGameRecords.value = {
      records: [],
      total: 0,
      highest_score: 0,
      avg_score: 0
    }
  } catch (error) {
    ElMessage.error('获取记录失败')
  }
}

const formatTime = (seconds) => {
  if (!seconds) return '-'
  const mins = Math.floor(seconds / 60)
  const secs = seconds % 60
  return `${mins}分${secs}秒`
}

const formatDate = (date) => {
  return dayjs(date).format('YYYY-MM-DD HH:mm:ss')
}

onMounted(() => {
  loadStats()
  loadGames()
})
</script>

<style lang="scss" scoped>
.games-manage {
  padding: 20px;
}

.stats-cards {
  margin-bottom: 20px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 15px;

  .stat-icon {
    width: 60px;
    height: 60px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    color: white;
  }

  .stat-info {
    flex: 1;

    .stat-value {
      font-size: 28px;
      font-weight: bold;
      color: #303133;
    }

    .stat-label {
      font-size: 14px;
      color: #909399;
      margin-top: 4px;
    }
  }
}

.main-card {
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
  }
}

.game-icon {
  font-size: 48px;
  line-height: 1;
  display: inline-block;
}

.game-stats {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

.records-stats {
  display: flex;
  gap: 40px;
  margin-bottom: 20px;
  padding: 20px;
  background: #f5f7fa;
  border-radius: 8px;
}
</style>
