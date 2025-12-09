<template>
  <div class="post-editor">
    <el-form :model="formData" :rules="rules" ref="formRef" label-width="80px">
      <el-form-item label="标题" prop="title">
        <el-input
          v-model="formData.title"
          placeholder="请输入帖子标题..."
          maxlength="200"
          show-word-limit
        />
      </el-form-item>

      <el-form-item label="分类" prop="category">
        <el-select v-model="formData.category" placeholder="选择分类">
          <el-option label="📚 学习交流" value="learning" />
          <el-option label="🏫 校园生活" value="campus" />
          <el-option label="📖 资源分享" value="resource" />
          <el-option label="❓ 问答求助" value="qa" />
          <el-option label="💭 随便聊聊" value="chat" />
        </el-select>
      </el-form-item>

      <el-form-item label="内容" prop="content">
        <el-input
          v-model="formData.content"
          type="textarea"
          :rows="8"
          placeholder="分享你的想法..."
          maxlength="5000"
          show-word-limit
        />
      </el-form-item>

      <el-form-item label="图片">
        <el-upload
          :action="uploadUrl"
          :headers="uploadHeaders"
          :on-success="handleUploadSuccess"
          :on-remove="handleRemove"
          :before-upload="beforeUpload"
          :file-list="fileList"
          list-type="picture-card"
          :limit="9"
        >
          <el-icon><Plus /></el-icon>
        </el-upload>
        <div class="upload-tip">最多上传9张图片，每张不超过5MB</div>
      </el-form-item>

      <el-form-item label="标签">
        <el-input
          v-model="formData.tags"
          placeholder="输入标签，用逗号分隔，如：Python,算法,考研"
        />
      </el-form-item>
    </el-form>

    <div class="editor-footer">
      <el-button @click="handleCancel">取消</el-button>
      <el-button type="primary" @click="handleSubmit" :loading="submitting">
        {{ isEdit ? '更新' : '发布' }}
      </el-button>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { createPost, updatePost } from '@/api/community'

const props = defineProps({
  post: {
    type: Object,
    default: null
  }
})

const emit = defineEmits(['success', 'cancel'])

const isEdit = computed(() => !!props.post)
const formRef = ref(null)
const submitting = ref(false)

const formData = reactive({
  title: '',
  category: '',
  content: '',
  tags: '',
  images: ''
})

const rules = {
  title: [{ required: true, message: '请输入标题', trigger: 'blur' }],
  category: [{ required: true, message: '请选择分类', trigger: 'change' }],
  content: [{ required: true, message: '请输入内容', trigger: 'blur' }]
}

const fileList = ref([])
const imageUrls = ref([])

const uploadUrl = computed(() => {
  return `${import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000'}/api/community/upload-image`
})

const uploadHeaders = computed(() => {
  const token = localStorage.getItem('token')
  return {
    'Authorization': `Bearer ${token}`
  }
})

// 初始化编辑数据
watch(() => props.post, (newPost) => {
  if (newPost) {
    formData.title = newPost.title
    formData.category = newPost.category
    formData.content = newPost.content
    formData.tags = newPost.tags || ''
    
    if (newPost.images) {
      try {
        const imgs = JSON.parse(newPost.images)
        imageUrls.value = imgs
        fileList.value = imgs.map((url, index) => ({
          uid: index,
          name: `image-${index}`,
          url: url
        }))
      } catch (e) {
        console.error('解析图片失败', e)
      }
    }
  }
}, { immediate: true })

const beforeUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  const isLt5M = file.size / 1024 / 1024 < 5

  if (!isImage) {
    ElMessage.error('只能上传图片文件!')
    return false
  }
  if (!isLt5M) {
    ElMessage.error('图片大小不能超过 5MB!')
    return false
  }
  return true
}

const handleUploadSuccess = (response) => {
  if (response.url) {
    imageUrls.value.push(response.url)
    formData.images = JSON.stringify(imageUrls.value)
  }
}

const handleRemove = (file) => {
  const index = fileList.value.findIndex(f => f.uid === file.uid)
  if (index > -1) {
    imageUrls.value.splice(index, 1)
    formData.images = JSON.stringify(imageUrls.value)
  }
}

const handleSubmit = async () => {
  try {
    await formRef.value.validate()
    submitting.value = true

    const data = {
      ...formData,
      images: imageUrls.value.length > 0 ? JSON.stringify(imageUrls.value) : null
    }

    if (isEdit.value) {
      await updatePost(props.post.id, data)
      ElMessage.success('更新成功')
    } else {
      await createPost(data)
      ElMessage.success('发布成功')
    }

    emit('success')
  } catch (error) {
    console.error('提交失败', error)
    if (error !== false) { // 不是表单验证错误
      ElMessage.error('操作失败，请重试')
    }
  } finally {
    submitting.value = false
  }
}

const handleCancel = () => {
  emit('cancel')
}
</script>

<style scoped lang="scss">
.post-editor {
  padding: 20px;

  .upload-tip {
    margin-top: 8px;
    font-size: 12px;
    color: #999;
  }

  .editor-footer {
    display: flex;
    justify-content: flex-end;
    gap: 10px;
    padding-top: 20px;
    border-top: 1px solid #eee;
  }
}
</style>
