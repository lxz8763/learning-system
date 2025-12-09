<template>
  <div class="profile-page">
    <!-- 顶部用户卡片 -->
    <div class="user-card">
      <div class="user-card-bg"></div>
      <div class="user-card-content">
        <div class="avatar-section">
          <el-upload
            class="avatar-uploader"
            :show-file-list="false"
            :before-upload="beforeAvatarUpload"
            :http-request="uploadAvatar"
          >
            <el-avatar :size="100" :src="avatarUrl">
              {{ userInfo.nickname?.[0] || userInfo.username?.[0] || 'U' }}
            </el-avatar>
            <div class="avatar-overlay">
              <el-icon><Camera /></el-icon>
            </div>
          </el-upload>
          <div class="user-basic">
            <h2>{{ userInfo.nickname || userInfo.username }}</h2>
            <p class="user-id">@{{ userInfo.username }}</p>
            <p class="user-bio">{{ userInfo.bio || '这个人很懒，还没有填写简介~' }}</p>
          </div>
        </div>
        <div class="user-badges">
          <div class="badge" v-if="stats.streak_days > 0">
            <el-icon><Trophy /></el-icon>
            <span>连续学习 {{ stats.streak_days }} 天</span>
          </div>
          <div class="badge" v-if="userInfo.study_goal">
            <el-icon><Aim /></el-icon>
            <span>{{ goalLabels[userInfo.study_goal] || userInfo.study_goal }}</span>
          </div>
          <div class="badge" v-if="userInfo.school">
            <el-icon><School /></el-icon>
            <span>{{ userInfo.school }}</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 统计卡片 -->
    <div class="stats-section">
      <h3 class="section-title">� 学习数据</h3>
      <div class="stats-grid">
        <div class="stat-card">
          <div class="stat-icon" style="background: linear-gradient(135deg, #667eea, #764ba2)">
            <el-icon><Reading /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.total_words }}</div>
            <div class="stat-label">学习单词</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon" style="background: linear-gradient(135deg, #11998e, #38ef7d)">
            <el-icon><SuccessFilled /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.mastered_words }}</div>
            <div class="stat-label">已掌握</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon" style="background: linear-gradient(135deg, #f093fb, #f5576c)">
            <el-icon><Notebook /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.total_notes }}</div>
            <div class="stat-label">学习笔记</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon" style="background: linear-gradient(135deg, #4facfe, #00f2fe)">
            <el-icon><Calendar /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.total_study_days }}</div>
            <div class="stat-label">学习天数</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon" style="background: linear-gradient(135deg, #fa709a, #fee140)">
            <el-icon><Timer /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ formatTime(stats.total_study_time) }}</div>
            <div class="stat-label">累计时长</div>
          </div>
        </div>
        <div class="stat-card">
          <div class="stat-icon" style="background: linear-gradient(135deg, #a8edea, #fed6e3)">
            <el-icon><TrendCharts /></el-icon>
          </div>
          <div class="stat-info">
            <div class="stat-value">{{ stats.accuracy_rate }}%</div>
            <div class="stat-label">正确率</div>
          </div>
        </div>
      </div>
    </div>

    <!-- 今日学习 -->
    <div class="today-section">
      <h3 class="section-title">🎯 今日学习</h3>
      <div class="today-stats">
        <div class="today-item">
          <el-progress 
            type="circle" 
            :percentage="Math.min(stats.words_today / 20 * 100, 100)"
            :width="80"
            :stroke-width="8"
            color="#667eea"
          >
            <template #default>
              <span class="progress-value">{{ stats.words_today }}</span>
            </template>
          </el-progress>
          <span class="today-label">新学单词</span>
        </div>
        <div class="today-item">
          <el-progress 
            type="circle" 
            :percentage="Math.min(stats.review_today / 50 * 100, 100)"
            :width="80"
            :stroke-width="8"
            color="#11998e"
          >
            <template #default>
              <span class="progress-value">{{ stats.review_today }}</span>
            </template>
          </el-progress>
          <span class="today-label">复习单词</span>
        </div>
      </div>
    </div>

    <!-- 设置区域 -->
    <div class="settings-section">
      <el-tabs v-model="activeTab" class="profile-tabs">
        <!-- 基本信息 -->
        <el-tab-pane label="基本信息" name="basic">
          <el-form :model="editForm" label-width="100px" class="edit-form">
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="昵称">
                  <el-input v-model="editForm.nickname" placeholder="请输入昵称" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="性别">
                  <el-select v-model="editForm.gender" placeholder="请选择" style="width: 100%">
                    <el-option label="男" value="male" />
                    <el-option label="女" value="female" />
                    <el-option label="保密" value="other" />
                  </el-select>
                </el-form-item>
              </el-col>
            </el-row>
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="生日">
                  <el-date-picker 
                    v-model="editForm.birthday" 
                    type="date" 
                    placeholder="选择日期"
                    style="width: 100%"
                    value-format="YYYY-MM-DD"
                  />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="手机号">
                  <el-input v-model="editForm.phone" placeholder="请输入手机号" />
                </el-form-item>
              </el-col>
            </el-row>
            <el-form-item label="个人简介">
              <el-input 
                v-model="editForm.bio" 
                type="textarea" 
                :rows="3"
                placeholder="介绍一下自己吧..."
                maxlength="200"
                show-word-limit
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="saveBasicInfo" :loading="saving">保存修改</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 学业信息 -->
        <el-tab-pane label="学业信息" name="education">
          <el-form :model="editForm" label-width="100px" class="edit-form">
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="学校">
                  <el-input v-model="editForm.school" placeholder="请输入学校名称" />
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="专业">
                  <el-input v-model="editForm.major" placeholder="请输入专业" />
                </el-form-item>
              </el-col>
            </el-row>
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="年级">
                  <el-select v-model="editForm.grade" placeholder="请选择" style="width: 100%">
                    <el-option label="大一" value="大一" />
                    <el-option label="大二" value="大二" />
                    <el-option label="大三" value="大三" />
                    <el-option label="大四" value="大四" />
                    <el-option label="研一" value="研一" />
                    <el-option label="研二" value="研二" />
                    <el-option label="研三" value="研三" />
                    <el-option label="已毕业" value="已毕业" />
                  </el-select>
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="学习目标">
                  <el-select v-model="editForm.study_goal" placeholder="请选择" style="width: 100%">
                    <el-option label="考研" value="考研" />
                    <el-option label="保研" value="保研" />
                    <el-option label="就业" value="就业" />
                    <el-option label="考公" value="考公" />
                    <el-option label="出国留学" value="留学" />
                    <el-option label="其他" value="其他" />
                  </el-select>
                </el-form-item>
              </el-col>
            </el-row>
            <el-form-item label="目标院校" v-if="editForm.study_goal === '考研' || editForm.study_goal === '保研'">
              <el-input v-model="editForm.target_school" placeholder="请输入目标院校" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="saveEducationInfo" :loading="saving">保存修改</el-button>
            </el-form-item>
          </el-form>
        </el-tab-pane>

        <!-- 账号安全 -->
        <el-tab-pane label="账号安全" name="security">
          <el-form :model="passwordForm" label-width="100px" class="edit-form">
            <el-form-item label="当前密码">
              <el-input 
                v-model="passwordForm.oldPassword" 
                type="password" 
                placeholder="请输入当前密码"
                show-password
              />
            </el-form-item>
            <el-form-item label="新密码">
              <el-input 
                v-model="passwordForm.newPassword" 
                type="password" 
                placeholder="请输入新密码（至少6位）"
                show-password
              />
            </el-form-item>
            <el-form-item label="确认密码">
              <el-input 
                v-model="passwordForm.confirmPassword" 
                type="password" 
                placeholder="请再次输入新密码"
                show-password
              />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="changePassword" :loading="changingPassword">
                修改密码
              </el-button>
            </el-form-item>
          </el-form>

          <el-divider />

          <div class="account-info">
            <h4>账号信息</h4>
            <p><strong>用户名：</strong>{{ userInfo.username }}</p>
            <p><strong>邮箱：</strong>{{ userInfo.email }}</p>
            <p><strong>注册时间：</strong>{{ formatDate(userInfo.created_at) }}</p>
          </div>
        </el-tab-pane>
      </el-tabs>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'
import { 
  Camera, Trophy, Aim, School, Reading, SuccessFilled, 
  Notebook, Calendar, Timer, TrendCharts 
} from '@element-plus/icons-vue'
import { userApi } from '@/api/user'
import { useUserStore } from '@/store/user'

const userStore = useUserStore()

// 后端地址
const API_BASE = 'http://localhost:8000'

// 默认头像
const defaultAvatar = 'https://cube.elemecdn.com/3/7c/3ea6beec64369c2642b92c6726f1epng.png'

// 计算头像URL
const avatarUrl = computed(() => {
  if (!userInfo.value.avatar) return defaultAvatar
  // 如果是完整URL直接返回，否则加上后端地址
  if (userInfo.value.avatar.startsWith('http')) return userInfo.value.avatar
  return API_BASE + userInfo.value.avatar
})

// 目标标签
const goalLabels = {
  '考研': '🎯 考研中',
  '保研': '🎓 保研中',
  '就业': '💼 求职中',
  '考公': '🏛️ 考公中',
  '留学': '✈️ 准备留学',
  '其他': '📚 学习中'
}

// 状态
const activeTab = ref('basic')
const saving = ref(false)
const changingPassword = ref(false)

// 用户信息
const userInfo = ref({})
const stats = ref({
  total_words: 0,
  mastered_words: 0,
  learning_words: 0,
  total_notes: 0,
  total_study_days: 0,
  streak_days: 0,
  total_study_time: 0,
  accuracy_rate: 0,
  words_today: 0,
  review_today: 0
})

// 编辑表单
const editForm = reactive({
  nickname: '',
  gender: '',
  birthday: '',
  phone: '',
  bio: '',
  school: '',
  major: '',
  grade: '',
  study_goal: '',
  target_school: ''
})

// 密码表单
const passwordForm = reactive({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})

// 初始化数据
onMounted(async () => {
  await fetchUserInfo()
  await fetchStats()
})

// 获取用户信息
const fetchUserInfo = async () => {
  try {
    const data = await userApi.getUserInfo()
    userInfo.value = data
    
    // 填充编辑表单
    editForm.nickname = data.nickname || ''
    editForm.gender = data.gender || ''
    editForm.birthday = data.birthday || ''
    editForm.phone = data.phone || ''
    editForm.bio = data.bio || ''
    editForm.school = data.school || ''
    editForm.major = data.major || ''
    editForm.grade = data.grade || ''
    editForm.study_goal = data.study_goal || ''
    editForm.target_school = data.target_school || ''
  } catch (error) {
    console.error('获取用户信息失败:', error)
  }
}

// 获取统计数据
const fetchStats = async () => {
  try {
    const data = await userApi.getStats()
    stats.value = data
  } catch (error) {
    console.error('获取统计数据失败:', error)
  }
}

// 上传头像前检查
const beforeAvatarUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  const isLt2M = file.size / 1024 / 1024 < 2

  if (!isImage) {
    ElMessage.error('只能上传图片文件！')
    return false
  }
  if (!isLt2M) {
    ElMessage.error('图片大小不能超过 2MB！')
    return false
  }
  return true
}

// 上传头像
const uploadAvatar = async ({ file }) => {
  try {
    const result = await userApi.uploadAvatar(file)
    // 更新本地用户信息
    userInfo.value.avatar = result.avatar
    // 更新store
    if (userStore.userInfo) {
      userStore.userInfo.avatar = result.avatar
      localStorage.setItem('userInfo', JSON.stringify(userStore.userInfo))
    }
    ElMessage.success('头像上传成功')
  } catch (error) {
    console.error('上传失败:', error)
    ElMessage.error('头像上传失败')
  }
}

// 保存基本信息
const saveBasicInfo = async () => {
  saving.value = true
  try {
    await userApi.updateUserInfo({
      nickname: editForm.nickname,
      gender: editForm.gender,
      birthday: editForm.birthday,
      phone: editForm.phone,
      bio: editForm.bio
    })
    await fetchUserInfo()
    userStore.fetchUserInfo()
    ElMessage.success('保存成功')
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}

// 保存学业信息
const saveEducationInfo = async () => {
  saving.value = true
  try {
    await userApi.updateUserInfo({
      school: editForm.school,
      major: editForm.major,
      grade: editForm.grade,
      study_goal: editForm.study_goal,
      target_school: editForm.target_school
    })
    await fetchUserInfo()
    ElMessage.success('保存成功')
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}

// 修改密码
const changePassword = async () => {
  if (!passwordForm.oldPassword) {
    return ElMessage.warning('请输入当前密码')
  }
  if (!passwordForm.newPassword) {
    return ElMessage.warning('请输入新密码')
  }
  if (passwordForm.newPassword.length < 6) {
    return ElMessage.warning('新密码长度至少6位')
  }
  if (passwordForm.newPassword !== passwordForm.confirmPassword) {
    return ElMessage.warning('两次输入的密码不一致')
  }

  changingPassword.value = true
  try {
    await userApi.changePassword(passwordForm.oldPassword, passwordForm.newPassword)
    ElMessage.success('密码修改成功')
    passwordForm.oldPassword = ''
    passwordForm.newPassword = ''
    passwordForm.confirmPassword = ''
  } catch (error) {
    ElMessage.error(error.response?.data?.detail || '密码修改失败')
  } finally {
    changingPassword.value = false
  }
}

// 格式化时间
const formatTime = (minutes) => {
  if (!minutes) return '0分钟'
  if (minutes < 60) return `${minutes}分钟`
  const hours = Math.floor(minutes / 60)
  const mins = minutes % 60
  return mins > 0 ? `${hours}小时${mins}分` : `${hours}小时`
}

// 格式化日期
const formatDate = (dateStr) => {
  if (!dateStr) return ''
  return new Date(dateStr).toLocaleDateString('zh-CN')
}
</script>

<style scoped>
.profile-page {
  max-width: 900px;
  margin: 0 auto;
  padding: 20px;
}

/* 用户卡片 */
.user-card {
  background: #fff;
  border-radius: 16px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0, 0, 0, 0.08);
  margin-bottom: 24px;
  position: relative;
}

.user-card-bg {
  height: 120px;
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
}

.user-card-content {
  padding: 0 24px 24px;
  margin-top: -50px;
}

.avatar-section {
  display: flex;
  align-items: flex-end;
  gap: 20px;
}

.avatar-uploader {
  position: relative;
  cursor: pointer;
}

.avatar-uploader :deep(.el-avatar) {
  border: 4px solid #fff;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.avatar-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100px;
  height: 100px;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.5);
  display: flex;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s;
  color: #fff;
  font-size: 24px;
}

.avatar-uploader:hover .avatar-overlay {
  opacity: 1;
}

.user-basic {
  padding-bottom: 10px;
}

.user-basic h2 {
  margin: 0 0 4px;
  font-size: 24px;
  color: #333;
}

.user-id {
  margin: 0 0 8px;
  color: #999;
  font-size: 14px;
}

.user-bio {
  margin: 0;
  color: #666;
  font-size: 14px;
  max-width: 400px;
}

.user-badges {
  display: flex;
  gap: 12px;
  margin-top: 16px;
  flex-wrap: wrap;
}

.badge {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 6px 12px;
  background: #f5f7fa;
  border-radius: 20px;
  font-size: 13px;
  color: #666;
}

.badge .el-icon {
  color: #667eea;
}

/* 统计部分 */
.section-title {
  font-size: 18px;
  margin: 0 0 16px;
  color: #333;
}

.stats-section, .today-section, .settings-section {
  background: #fff;
  border-radius: 16px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
}

.stats-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}

.stat-card {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 16px;
  background: #fafafa;
  border-radius: 12px;
  transition: transform 0.2s, box-shadow 0.2s;
}

.stat-card:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
}

.stat-icon {
  width: 48px;
  height: 48px;
  border-radius: 12px;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-size: 24px;
}

.stat-value {
  font-size: 24px;
  font-weight: 600;
  color: #333;
}

.stat-label {
  font-size: 13px;
  color: #999;
  margin-top: 2px;
}

/* 今日学习 */
.today-stats {
  display: flex;
  gap: 40px;
  justify-content: center;
}

.today-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 12px;
}

.progress-value {
  font-size: 20px;
  font-weight: 600;
  color: #333;
}

.today-label {
  font-size: 14px;
  color: #666;
}

/* 设置部分 */
.profile-tabs :deep(.el-tabs__header) {
  margin-bottom: 24px;
}

.edit-form {
  max-width: 600px;
}

.account-info {
  padding: 20px;
  background: #f5f7fa;
  border-radius: 8px;
}

.account-info h4 {
  margin: 0 0 16px;
  color: #333;
}

.account-info p {
  margin: 8px 0;
  color: #666;
}

/* 响应式 */
@media (max-width: 768px) {
  .stats-grid {
    grid-template-columns: repeat(2, 1fr);
  }
  
  .avatar-section {
    flex-direction: column;
    align-items: center;
    text-align: center;
  }
  
  .user-bio {
    max-width: 100%;
  }
  
  .user-badges {
    justify-content: center;
  }
}
</style>
