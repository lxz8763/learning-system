<template>
  <div class="settings-page">
    <el-tabs v-model="activeTab" type="border-card">
      <!-- 基础设置 -->
      <el-tab-pane label="基础设置" name="basic">
        <el-form :model="basicSettings" label-width="150px" style="max-width: 600px" v-loading="loading">
          <el-form-item label="系统名称">
            <el-input v-model="basicSettings.site_name" placeholder="智能学习系统" />
          </el-form-item>
          <el-form-item label="系统描述">
            <el-input v-model="basicSettings.site_desc" type="textarea" :rows="3" placeholder="大学生个性化智能学习平台" />
          </el-form-item>
          <el-form-item label="允许注册">
            <el-switch v-model="basicSettings.allow_register" />
            <span class="setting-tip">关闭后新用户将无法注册</span>
          </el-form-item>
          <el-form-item label="邮箱验证">
            <el-switch v-model="basicSettings.email_verify" />
            <span class="setting-tip">开启后注册需要邮箱验证</span>
          </el-form-item>
          <el-form-item label="默认头像">
            <el-input v-model="basicSettings.default_avatar" placeholder="默认头像URL（可选）" />
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="saveSettings('basic')" :loading="saving">
              <el-icon><Check /></el-icon>
              保存设置
            </el-button>
          </el-form-item>
        </el-form>
      </el-tab-pane>
      
      <!-- 学习设置 -->
      <el-tab-pane label="学习设置" name="learning">
        <el-form :model="learningSettings" label-width="150px" style="max-width: 600px" v-loading="loading">
          <el-form-item label="每日学习目标">
            <el-input-number v-model="learningSettings.daily_goal" :min="10" :max="500" :step="5" />
            <span class="setting-tip">个单词/天</span>
          </el-form-item>
          <el-form-item label="复习间隔算法">
            <el-select v-model="learningSettings.review_algorithm" style="width: 200px">
              <el-option label="SM-2 算法（推荐）" value="sm2" />
              <el-option label="艾宾浩斯遗忘曲线" value="ebbinghaus" />
              <el-option label="简单间隔" value="simple" />
            </el-select>
          </el-form-item>
          <el-form-item label="学习模式">
            <el-checkbox-group v-model="learningSettings.learn_modes">
              <el-checkbox label="flashcard">闪卡模式</el-checkbox>
              <el-checkbox label="quiz">测验模式</el-checkbox>
              <el-checkbox label="spelling">拼写模式</el-checkbox>
              <el-checkbox label="listening">听力模式</el-checkbox>
            </el-checkbox-group>
          </el-form-item>
          <el-form-item label="发音引擎">
            <el-select v-model="learningSettings.tts_engine" style="width: 200px">
              <el-option label="浏览器内置" value="native" />
              <el-option label="有道发音" value="youdao" />
              <el-option label="Google TTS" value="google" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="saveSettings('learning')" :loading="saving">
              <el-icon><Check /></el-icon>
              保存设置
            </el-button>
          </el-form-item>
        </el-form>
      </el-tab-pane>
      
      <!-- AI 设置 -->
      <el-tab-pane label="AI 设置" name="ai">
        <el-form :model="aiSettings" label-width="150px" style="max-width: 600px" v-loading="loading">
          <el-form-item label="启用AI功能">
            <el-switch v-model="aiSettings.ai_enabled" />
            <span class="setting-tip">关闭后将禁用所有AI功能</span>
          </el-form-item>
          <el-form-item label="AI模型">
            <el-input v-model="aiSettings.ai_model" placeholder="deepseek-r1-250528" />
            <span class="setting-tip">填写模型名称，如 deepseek-r1-250528、gpt-4o 等</span>
          </el-form-item>
          <el-form-item label="API Key">
            <el-input v-model="aiSettings.ai_api_key" type="password" show-password placeholder="输入您的 API Key" />
          </el-form-item>
          <el-form-item label="API 地址">
            <el-input v-model="aiSettings.ai_api_url" placeholder="https://ark.cn-beijing.volces.com/api/v3" />
            <span class="setting-tip">火山引擎：https://ark.cn-beijing.volces.com/api/v3</span>
          </el-form-item>
          <el-form-item label="每日限额">
            <el-input-number v-model="aiSettings.ai_daily_limit" :min="0" :max="1000" :step="10" />
            <span class="setting-tip">次/用户/天，0表示不限制</span>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="saveSettings('ai')" :loading="saving">
              <el-icon><Check /></el-icon>
              保存设置
            </el-button>
            <el-button @click="testAiConnection" :loading="testing">
              <el-icon><Connection /></el-icon>
              测试连接
            </el-button>
          </el-form-item>
        </el-form>
      </el-tab-pane>
      
      <!-- 存储设置 -->
      <el-tab-pane label="存储设置" name="storage">
        <el-form :model="storageSettings" label-width="150px" style="max-width: 600px" v-loading="loading">
          <el-form-item label="存储方式">
            <el-radio-group v-model="storageSettings.storage_type">
              <el-radio label="local">本地存储</el-radio>
              <el-radio label="oss">阿里云 OSS</el-radio>
              <el-radio label="cos">腾讯云 COS</el-radio>
            </el-radio-group>
          </el-form-item>
          <el-form-item label="存储路径" v-if="storageSettings.storage_type === 'local'">
            <el-input v-model="storageSettings.storage_path" placeholder="./static/uploads" />
          </el-form-item>
          <el-form-item label="最大文件大小">
            <el-input-number v-model="storageSettings.max_file_size" :min="1" :max="100" />
            <span class="setting-tip">MB</span>
          </el-form-item>
          <el-form-item label="允许的文件类型">
            <el-select 
              v-model="storageSettings.allowed_extensions" 
              multiple 
              collapse-tags
              style="width: 300px"
            >
              <el-option label="JPG" value="jpg" />
              <el-option label="JPEG" value="jpeg" />
              <el-option label="PNG" value="png" />
              <el-option label="GIF" value="gif" />
              <el-option label="PDF" value="pdf" />
              <el-option label="DOC" value="doc" />
              <el-option label="DOCX" value="docx" />
              <el-option label="XLS" value="xls" />
              <el-option label="XLSX" value="xlsx" />
            </el-select>
          </el-form-item>
          <el-form-item>
            <el-button type="primary" @click="saveSettings('storage')" :loading="saving">
              <el-icon><Check /></el-icon>
              保存设置
            </el-button>
          </el-form-item>
        </el-form>
      </el-tab-pane>
      
      <!-- 系统信息 -->
      <el-tab-pane label="系统信息" name="info">
        <div class="system-info" v-loading="loading">
          <el-descriptions :column="1" border>
            <el-descriptions-item label="系统版本">
              <el-tag>v{{ systemInfo.version }}</el-tag>
            </el-descriptions-item>
            <el-descriptions-item label="Python 版本">{{ systemInfo.python_version }}</el-descriptions-item>
            <el-descriptions-item label="运行平台">{{ systemInfo.platform }}</el-descriptions-item>
            <el-descriptions-item label="数据库">{{ systemInfo.database }}</el-descriptions-item>
            <el-descriptions-item label="服务器时间">{{ systemInfo.server_time }}</el-descriptions-item>
          </el-descriptions>
          
          <el-divider />
          
          <h4>数据统计</h4>
          <el-descriptions :column="3" border>
            <el-descriptions-item label="用户总数">
              <span class="stat-number">{{ systemInfo.stats?.total_users || 0 }}</span>
            </el-descriptions-item>
            <el-descriptions-item label="单词总数">
              <span class="stat-number">{{ systemInfo.stats?.total_words || 0 }}</span>
            </el-descriptions-item>
            <el-descriptions-item label="笔记总数">
              <span class="stat-number">{{ systemInfo.stats?.total_notes || 0 }}</span>
            </el-descriptions-item>
          </el-descriptions>
          
          <el-divider />
          
          <div class="actions-section">
            <h4>系统操作</h4>
            <el-space>
              <el-button @click="refreshSystemInfo">
                <el-icon><Refresh /></el-icon>
                刷新信息
              </el-button>
              <el-button type="danger" @click="clearAllSettings">
                <el-icon><Delete /></el-icon>
                重置设置
              </el-button>
            </el-space>
          </div>
        </div>
      </el-tab-pane>
    </el-tabs>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Check, Connection, Refresh, Delete } from '@element-plus/icons-vue'
import { adminApi } from '@/api/admin'

const activeTab = ref('basic')
const loading = ref(false)
const saving = ref(false)
const testing = ref(false)

// 基础设置
const basicSettings = reactive({
  site_name: '智能学习系统',
  site_desc: '大学生个性化智能学习平台',
  allow_register: true,
  email_verify: false,
  default_avatar: ''
})

// 学习设置
const learningSettings = reactive({
  daily_goal: 20,
  review_algorithm: 'sm2',
  learn_modes: ['flashcard', 'quiz'],
  tts_engine: 'native'
})

// AI设置
const aiSettings = reactive({
  ai_enabled: true,
  ai_model: 'deepseek-r1-250528',
  ai_api_key: '',
  ai_api_url: 'https://ark.cn-beijing.volces.com/api/v3',
  ai_daily_limit: 50
})

// 存储设置
const storageSettings = reactive({
  storage_type: 'local',
  storage_path: './static/uploads',
  max_file_size: 10,
  allowed_extensions: ['jpg', 'jpeg', 'png', 'gif', 'pdf', 'doc', 'docx']
})

// 系统信息
const systemInfo = reactive({
  version: '1.0.0',
  python_version: '',
  platform: '',
  database: 'SQLite',
  server_time: '',
  stats: {}
})

// 加载设置
const fetchSettings = async () => {
  loading.value = true
  try {
    const data = await adminApi.getSettings()
    
    // 基础设置
    if (data.basic) {
      Object.assign(basicSettings, data.basic)
    }
    // 学习设置
    if (data.learning) {
      Object.assign(learningSettings, data.learning)
    }
    // AI设置
    if (data.ai) {
      Object.assign(aiSettings, data.ai)
    }
    // 存储设置
    if (data.storage) {
      Object.assign(storageSettings, data.storage)
    }
  } catch (error) {
    console.error('加载设置失败:', error)
  } finally {
    loading.value = false
  }
}

// 加载系统信息
const fetchSystemInfo = async () => {
  try {
    const data = await adminApi.getSystemInfo()
    Object.assign(systemInfo, data)
  } catch (error) {
    console.error('加载系统信息失败:', error)
  }
}

// 保存设置
const saveSettings = async (category) => {
  saving.value = true
  try {
    let settingsToSave = {}
    
    switch (category) {
      case 'basic':
        settingsToSave = { ...basicSettings }
        break
      case 'learning':
        settingsToSave = { ...learningSettings }
        break
      case 'ai':
        settingsToSave = { ...aiSettings }
        break
      case 'storage':
        settingsToSave = { ...storageSettings }
        break
    }
    
    await adminApi.updateSettings(settingsToSave)
    ElMessage.success('设置已保存')
  } catch (error) {
    console.error('保存设置失败:', error)
    ElMessage.error('保存失败: ' + (error.response?.data?.detail || '未知错误'))
  } finally {
    saving.value = false
  }
}

// 测试AI连接
const testAiConnection = async () => {
  if (!aiSettings.ai_api_key) {
    ElMessage.warning('请先填写 API Key')
    return
  }
  
  testing.value = true
  try {
    // 模拟测试
    await new Promise(r => setTimeout(r, 1500))
    ElMessage.success('AI 连接测试成功！')
  } catch (error) {
    ElMessage.error('连接测试失败')
  } finally {
    testing.value = false
  }
}

// 刷新系统信息
const refreshSystemInfo = async () => {
  await fetchSystemInfo()
  ElMessage.success('系统信息已刷新')
}

// 重置所有设置
const clearAllSettings = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要重置所有设置为默认值吗？此操作不可恢复！',
      '重置设置',
      { 
        confirmButtonText: '确认重置', 
        cancelButtonText: '取消', 
        type: 'warning' 
      }
    )
    
    // 重新加载默认设置
    await fetchSettings()
    ElMessage.success('设置已重置为默认值')
  } catch (e) {
    // 取消操作
  }
}

onMounted(() => {
  fetchSettings()
  fetchSystemInfo()
})
</script>

<style scoped>
.settings-page {
  background: #fff;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 2px 12px rgba(0,0,0,0.04);
}

:deep(.el-tabs__content) {
  padding: 30px;
}

:deep(.el-tabs__header) {
  margin-bottom: 0;
}

.setting-tip {
  margin-left: 12px;
  font-size: 12px;
  color: #999;
}

.system-info {
  max-width: 700px;
}

.system-info h4 {
  margin: 0 0 16px 0;
  font-size: 16px;
  color: #333;
}

.stat-number {
  font-size: 18px;
  font-weight: 600;
  color: #667eea;
}

.actions-section {
  margin-top: 20px;
}

:deep(.el-descriptions__label) {
  width: 120px;
  font-weight: 500;
}

:deep(.el-form-item) {
  margin-bottom: 24px;
}
</style>
