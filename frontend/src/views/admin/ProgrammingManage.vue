<template>
  <div class="programming-management">
    <!-- 统计卡片 -->
    <div class="stats-cards">
      <div class="stat-card">
        <div class="stat-icon languages">
          <el-icon><Monitor /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.totalLanguages }}</div>
          <div class="stat-label">编程语言</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon courses">
          <el-icon><Reading /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.totalCourses }}</div>
          <div class="stat-label">课程总数</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon lessons">
          <el-icon><Document /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.totalLessons }}</div>
          <div class="stat-label">章节总数</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon exercises">
          <el-icon><Edit /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.totalExercises }}</div>
          <div class="stat-label">练习题数</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon users">
          <el-icon><User /></el-icon>
        </div>
        <div class="stat-info">
          <div class="stat-value">{{ stats.totalLearners }}</div>
          <div class="stat-label">学习人数</div>
        </div>
      </div>
    </div>

    <!-- 标签页 -->
    <el-tabs v-model="activeTab" class="management-tabs">
      <!-- 语言管理 -->
      <el-tab-pane label="编程语言" name="languages">
        <div class="tab-header">
          <el-button type="primary" @click="showLanguageDialog()">
            <el-icon><Plus /></el-icon>
            添加语言
          </el-button>
        </div>
        <el-table :data="languages" v-loading="loading" stripe>
          <el-table-column prop="id" label="ID" width="60" />
          <el-table-column label="图标" width="80" align="center">
            <template #default="{ row }">
              <span class="lang-icon">{{ row.icon }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="name" label="语言名称" width="120" />
          <el-table-column prop="slug" label="标识" width="100" />
          <el-table-column label="颜色" width="100">
            <template #default="{ row }">
              <div class="color-preview" :style="{ background: row.color }"></div>
            </template>
          </el-table-column>
          <el-table-column prop="difficulty" label="难度" width="100">
            <template #default="{ row }">
              <el-rate v-model="row.difficulty" disabled :max="5" />
            </template>
          </el-table-column>
          <el-table-column prop="course_count" label="课程数" width="80" align="center" />
          <el-table-column prop="sort_order" label="排序" width="80" align="center" />
          <el-table-column label="状态" width="80">
            <template #default="{ row }">
              <el-tag :type="row.is_active ? 'success' : 'info'" size="small">
                {{ row.is_active ? '启用' : '禁用' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="150" fixed="right">
            <template #default="{ row }">
              <el-button text type="primary" size="small" @click="showLanguageDialog(row)">编辑</el-button>
              <el-button text :type="row.is_active ? 'warning' : 'success'" size="small" @click="toggleLanguageStatus(row)">
                {{ row.is_active ? '禁用' : '启用' }}
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <!-- 课程管理 -->
      <el-tab-pane label="课程管理" name="courses">
        <div class="tab-header">
          <el-select v-model="courseFilter.languageId" placeholder="选择语言" clearable @change="fetchCourses" style="width: 150px; margin-right: 12px;">
            <el-option v-for="lang in languages" :key="lang.id" :label="lang.name" :value="lang.id" />
          </el-select>
          <el-button type="primary" @click="showCourseDialog()">
            <el-icon><Plus /></el-icon>
            添加课程
          </el-button>
        </div>
        <el-table :data="courses" v-loading="loading" stripe>
          <el-table-column prop="id" label="ID" width="60" />
          <el-table-column label="图标" width="60" align="center">
            <template #default="{ row }">{{ row.icon }}</template>
          </el-table-column>
          <el-table-column prop="title" label="课程标题" min-width="200" />
          <el-table-column label="所属语言" width="100">
            <template #default="{ row }">
              {{ getLanguageName(row.language_id) }}
            </template>
          </el-table-column>
          <el-table-column prop="level_name" label="级别" width="80" />
          <el-table-column prop="lesson_count" label="章节数" width="80" align="center" />
          <el-table-column prop="sort_order" label="排序" width="80" align="center" />
          <el-table-column label="状态" width="80">
            <template #default="{ row }">
              <el-tag :type="row.is_active ? 'success' : 'info'" size="small">
                {{ row.is_active ? '启用' : '禁用' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200" fixed="right">
            <template #default="{ row }">
              <el-button text type="primary" size="small" @click="showCourseDialog(row)">编辑</el-button>
              <el-button text type="info" size="small" @click="manageLessons(row)">章节</el-button>
              <el-button text :type="row.is_active ? 'warning' : 'success'" size="small" @click="toggleCourseStatus(row)">
                {{ row.is_active ? '禁用' : '启用' }}
              </el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <!-- 章节管理 -->
      <el-tab-pane label="章节管理" name="lessons">
        <div class="tab-header">
          <el-select v-model="lessonFilter.languageId" placeholder="选择语言" clearable @change="onLessonLanguageChange" style="width: 150px; margin-right: 12px;">
            <el-option v-for="lang in languages" :key="lang.id" :label="lang.name" :value="lang.id">
              <span>{{ lang.icon }} {{ lang.name }}</span>
            </el-option>
          </el-select>
          <el-select v-model="lessonFilter.courseId" placeholder="选择课程" clearable @change="fetchLessons" style="width: 200px; margin-right: 12px;" :disabled="!lessonFilter.languageId">
            <el-option v-for="course in filteredCourses" :key="course.id" :label="course.title" :value="course.id" />
          </el-select>
          <el-button type="primary" @click="showLessonDialog()" :disabled="!lessonFilter.courseId">
            <el-icon><Plus /></el-icon>
            添加章节
          </el-button>
        </div>
        <el-table :data="lessons" v-loading="loading" stripe>
          <el-table-column prop="id" label="ID" width="60" />
          <el-table-column prop="title" label="章节标题" min-width="200" />
          <el-table-column label="所属课程" width="150">
            <template #default="{ row }">
              {{ getCourseName(row.course_id) }}
            </template>
          </el-table-column>
          <el-table-column prop="estimated_time" label="预计时间" width="100">
            <template #default="{ row }">{{ row.estimated_time }}分钟</template>
          </el-table-column>
          <el-table-column prop="exercise_count" label="练习题" width="80" align="center" />
          <el-table-column prop="sort_order" label="排序" width="80" align="center" />
          <el-table-column label="状态" width="80">
            <template #default="{ row }">
              <el-tag :type="row.is_active ? 'success' : 'info'" size="small">
                {{ row.is_active ? '启用' : '禁用' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="250" fixed="right">
            <template #default="{ row }">
              <el-button text type="primary" size="small" @click="showLessonDialog(row)">编辑</el-button>
              <el-button text type="success" size="small" @click="previewLesson(row)">预览</el-button>
              <el-button text type="info" size="small" @click="manageExercises(row)">练习</el-button>
              <el-button text type="danger" size="small" @click="deleteLesson(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>

      <!-- 练习题管理 -->
      <el-tab-pane label="练习题管理" name="exercises">
        <div class="tab-header">
          <el-select v-model="exerciseFilter.languageId" placeholder="选择语言" clearable @change="onExerciseLanguageChange" style="width: 150px; margin-right: 12px;">
            <el-option v-for="lang in languages" :key="lang.id" :label="lang.name" :value="lang.id">
              <span>{{ lang.icon }} {{ lang.name }}</span>
            </el-option>
          </el-select>
          <el-select v-model="exerciseFilter.courseId" placeholder="选择课程" clearable @change="onExerciseCourseChange" style="width: 180px; margin-right: 12px;" :disabled="!exerciseFilter.languageId">
            <el-option v-for="course in exerciseFilterCourses" :key="course.id" :label="course.title" :value="course.id" />
          </el-select>
          <el-select v-model="exerciseFilter.lessonId" placeholder="选择章节" clearable @change="fetchExercises" style="width: 180px; margin-right: 12px;" :disabled="!exerciseFilter.courseId">
            <el-option v-for="lesson in exerciseFilterLessons" :key="lesson.id" :label="lesson.title" :value="lesson.id" />
          </el-select>
          <el-select v-model="exerciseFilter.type" placeholder="题目类型" clearable @change="fetchExercises" style="width: 120px; margin-right: 12px;">
            <el-option label="选择题" value="choice" />
            <el-option label="填空题" value="fill" />
            <el-option label="编程题" value="code" />
          </el-select>
          <el-button type="primary" @click="showExerciseDialog()" :disabled="!exerciseFilter.lessonId">
            <el-icon><Plus /></el-icon>
            添加练习题
          </el-button>
        </div>
        <el-table :data="exercises" v-loading="loading" stripe>
          <el-table-column prop="id" label="ID" width="60" />
          <el-table-column prop="title" label="题目标题" min-width="200" />
          <el-table-column label="类型" width="100">
            <template #default="{ row }">
              <el-tag :type="getExerciseTypeTag(row.type)" size="small">
                {{ getExerciseTypeName(row.type) }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column prop="difficulty" label="难度" width="100">
            <template #default="{ row }">
              <el-rate v-model="row.difficulty" disabled :max="3" />
            </template>
          </el-table-column>
          <el-table-column prop="points" label="分值" width="80" align="center" />
          <el-table-column prop="sort_order" label="排序" width="80" align="center" />
          <el-table-column label="状态" width="80">
            <template #default="{ row }">
              <el-tag :type="row.is_active ? 'success' : 'info'" size="small">
                {{ row.is_active ? '启用' : '禁用' }}
              </el-tag>
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200" fixed="right">
            <template #default="{ row }">
              <el-button text type="primary" size="small" @click="showExerciseDialog(row)">编辑</el-button>
              <el-button text type="success" size="small" @click="previewExercise(row)">预览</el-button>
              <el-button text type="danger" size="small" @click="deleteExercise(row)">删除</el-button>
            </template>
          </el-table-column>
        </el-table>
      </el-tab-pane>
    </el-tabs>

    <!-- 语言编辑对话框 -->
    <el-dialog v-model="languageDialog.visible" :title="languageDialog.isEdit ? '编辑语言' : '添加语言'" width="500px">
      <el-form :model="languageForm" label-width="80px">
        <el-form-item label="名称" required>
          <el-input v-model="languageForm.name" placeholder="如: Python" />
        </el-form-item>
        <el-form-item label="标识" required>
          <el-input v-model="languageForm.slug" placeholder="如: python" />
        </el-form-item>
        <el-form-item label="图标">
          <el-input v-model="languageForm.icon" placeholder="如: 🐍" style="width: 100px;" />
        </el-form-item>
        <el-form-item label="颜色">
          <el-color-picker v-model="languageForm.color" />
        </el-form-item>
        <el-form-item label="难度">
          <el-rate v-model="languageForm.difficulty" :max="5" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="languageForm.sort_order" :min="0" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="languageForm.description" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="languageDialog.visible = false">取消</el-button>
        <el-button type="primary" @click="saveLanguage" :loading="saving">保存</el-button>
      </template>
    </el-dialog>

    <!-- 课程编辑对话框 -->
    <el-dialog v-model="courseDialog.visible" :title="courseDialog.isEdit ? '编辑课程' : '添加课程'" width="500px">
      <el-form :model="courseForm" label-width="80px">
        <el-form-item label="所属语言" required>
          <el-select v-model="courseForm.language_id" placeholder="选择语言" style="width: 100%;">
            <el-option v-for="lang in languages" :key="lang.id" :label="lang.name" :value="lang.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="课程标题" required>
          <el-input v-model="courseForm.title" placeholder="如: Python 基础入门" />
        </el-form-item>
        <el-form-item label="课程级别" required>
          <el-select v-model="courseForm.level" style="width: 100%;">
            <el-option label="入门" value="beginner" />
            <el-option label="基础" value="basic" />
            <el-option label="进阶" value="advanced" />
            <el-option label="实战" value="project" />
          </el-select>
        </el-form-item>
        <el-form-item label="图标">
          <el-input v-model="courseForm.icon" placeholder="如: 📖" style="width: 100px;" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="courseForm.sort_order" :min="0" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="courseForm.description" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="courseDialog.visible = false">取消</el-button>
        <el-button type="primary" @click="saveCourse" :loading="saving">保存</el-button>
      </template>
    </el-dialog>

    <!-- 章节编辑对话框 -->
    <el-dialog v-model="lessonDialog.visible" :title="lessonDialog.isEdit ? '编辑章节' : '添加章节'" width="1000px" class="lesson-dialog">
      <el-form :model="lessonForm" label-width="80px">
        <el-form-item label="章节标题" required>
          <el-input v-model="lessonForm.title" placeholder="如: 变量与数据类型" />
        </el-form-item>
        
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="预计时间">
              <el-input-number v-model="lessonForm.estimated_time" :min="5" :step="5" style="width: 100%;" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="排序">
              <el-input-number v-model="lessonForm.sort_order" :min="0" style="width: 100%;" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item label="知识要点">
          <div class="key-points-editor">
            <el-tag v-for="(point, idx) in lessonForm.key_points" :key="idx" closable @close="lessonForm.key_points.splice(idx, 1)" size="large" class="key-point-tag">
              {{ point }}
            </el-tag>
            <el-input v-model="newKeyPoint" placeholder="输入后回车添加" style="width: 200px;" 
                      @keyup.enter="addKeyPoint" size="small">
              <template #append>
                <el-button @click="addKeyPoint"><el-icon><Plus /></el-icon></el-button>
              </template>
            </el-input>
          </div>
        </el-form-item>
        
        <el-tabs v-model="lessonEditTab" class="lesson-edit-tabs">
          <el-tab-pane label="教学内容" name="content">
            <div class="editor-container">
              <div class="editor-pane">
                <div class="editor-header">
                  <span>Markdown 编辑</span>
                  <el-button-group size="small">
                    <el-button @click="insertMarkdown('**粗体**')">B</el-button>
                    <el-button @click="insertMarkdown('`代码`')">Code</el-button>
                    <el-button @click="insertMarkdown('```\n代码块\n```')">Block</el-button>
                    <el-button @click="insertMarkdown('- 列表项')">List</el-button>
                  </el-button-group>
                </div>
                <el-input ref="contentEditor" v-model="lessonForm.content" type="textarea" :rows="12" 
                          placeholder="支持 Markdown 格式" class="code-textarea" />
              </div>
              <div class="preview-pane" v-if="lessonForm.content">
                <div class="editor-header">
                  <span>预览</span>
                </div>
                <div class="markdown-preview" v-html="renderMarkdown(lessonForm.content)"></div>
              </div>
            </div>
          </el-tab-pane>
          <el-tab-pane label="示例代码" name="code">
            <el-input v-model="lessonForm.code_example" type="textarea" :rows="12" 
                      placeholder="代码示例" class="code-textarea" />
          </el-tab-pane>
        </el-tabs>
      </el-form>
      <template #footer>
        <el-button @click="lessonDialog.visible = false">取消</el-button>
        <el-button type="primary" @click="saveLesson" :loading="saving">保存</el-button>
      </template>
    </el-dialog>

    <!-- 练习题编辑对话框 -->
    <el-dialog v-model="exerciseDialog.visible" :title="exerciseDialog.isEdit ? '编辑练习题' : '添加练习题'" width="800px">
      <el-form :model="exerciseForm" label-width="80px">
        <el-form-item label="题目类型" required>
          <el-radio-group v-model="exerciseForm.type">
            <el-radio value="choice">选择题</el-radio>
            <el-radio value="fill">填空题</el-radio>
            <el-radio value="code">编程题</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="题目标题" required>
          <el-input v-model="exerciseForm.title" placeholder="题目标题" />
        </el-form-item>
        <el-form-item label="题目描述">
          <el-input v-model="exerciseForm.description" type="textarea" :rows="2" />
        </el-form-item>
        
        <!-- 选择题选项 -->
        <el-form-item v-if="exerciseForm.type === 'choice'" label="选项">
          <div class="options-editor">
            <div v-for="(opt, idx) in exerciseForm.options" :key="idx" class="option-item">
              <span class="option-key">{{ String.fromCharCode(65 + idx) }}.</span>
              <el-input v-model="exerciseForm.options[idx]" placeholder="选项内容" />
              <el-button text type="danger" @click="exerciseForm.options.splice(idx, 1)" :disabled="exerciseForm.options.length <= 2">
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
            <el-button text type="primary" @click="exerciseForm.options.push('')" :disabled="exerciseForm.options.length >= 6">
              <el-icon><Plus /></el-icon> 添加选项
            </el-button>
          </div>
        </el-form-item>
        
        <el-form-item v-if="exerciseForm.type === 'choice'" label="正确答案">
          <el-radio-group v-model="exerciseForm.answer">
            <el-radio v-for="(opt, idx) in exerciseForm.options" :key="idx" :value="String.fromCharCode(65 + idx)">
              {{ String.fromCharCode(65 + idx) }}
            </el-radio>
          </el-radio-group>
        </el-form-item>
        
        <!-- 填空题答案 -->
        <el-form-item v-if="exerciseForm.type === 'fill'" label="正确答案">
          <el-input v-model="exerciseForm.answer" placeholder="填空题答案" />
        </el-form-item>
        
        <!-- 编程题 -->
        <el-form-item v-if="exerciseForm.type === 'code'" label="初始代码">
          <el-input v-model="exerciseForm.initial_code" type="textarea" :rows="5" placeholder="初始代码模板" />
        </el-form-item>
        
        <el-form-item v-if="exerciseForm.type === 'code'" label="测试用例">
          <div class="test-cases-editor">
            <div v-for="(tc, idx) in exerciseForm.test_cases" :key="idx" class="test-case-item">
              <div class="tc-row">
                <span>输入:</span>
                <el-input v-model="tc.input" placeholder="输入 (可为空)" />
              </div>
              <div class="tc-row">
                <span>期望:</span>
                <el-input v-model="tc.expected_output" placeholder="期望输出" />
              </div>
              <el-button text type="danger" @click="exerciseForm.test_cases.splice(idx, 1)" :disabled="exerciseForm.test_cases.length <= 1">
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
            <el-button text type="primary" @click="exerciseForm.test_cases.push({input: '', expected_output: ''})">
              <el-icon><Plus /></el-icon> 添加测试用例
            </el-button>
          </div>
        </el-form-item>
        
        <el-form-item v-if="exerciseForm.type === 'code'" label="参考答案">
          <el-input v-model="exerciseForm.answer" type="textarea" :rows="5" placeholder="参考答案代码" />
        </el-form-item>
        
        <el-row :gutter="20">
          <el-col :span="8">
            <el-form-item label="难度">
              <el-rate v-model="exerciseForm.difficulty" :max="3" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="分值">
              <el-input-number v-model="exerciseForm.points" :min="5" :step="5" />
            </el-form-item>
          </el-col>
          <el-col :span="8">
            <el-form-item label="排序">
              <el-input-number v-model="exerciseForm.sort_order" :min="0" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item label="提示">
          <el-input v-model="exerciseForm.hint" placeholder="答题提示" />
        </el-form-item>
        <el-form-item label="解析">
          <el-input v-model="exerciseForm.solution" type="textarea" :rows="3" placeholder="答案解析" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="exerciseDialog.visible = false">取消</el-button>
        <el-button type="primary" @click="saveExercise" :loading="saving">保存</el-button>
      </template>
    </el-dialog>
    
    <!-- 章节预览对话框 -->
    <el-dialog v-model="lessonPreview.visible" title="章节预览" width="800px" class="preview-dialog">
      <div class="lesson-preview" v-if="lessonPreview.data">
        <div class="preview-header">
          <h2>{{ lessonPreview.data.title }}</h2>
          <div class="meta">
            <el-tag type="info" size="small">{{ lessonPreview.data.estimated_time }}分钟</el-tag>
            <el-tag v-if="lessonPreview.data.exercise_count" type="success" size="small">{{ lessonPreview.data.exercise_count }}道练习</el-tag>
          </div>
        </div>
        
        <div class="preview-section" v-if="lessonPreview.data.key_points?.length">
          <h4>📌 知识要点</h4>
          <ul class="key-points-list">
            <li v-for="(point, idx) in lessonPreview.data.key_points" :key="idx">{{ point }}</li>
          </ul>
        </div>
        
        <div class="preview-section" v-if="lessonPreview.data.content">
          <h4>📖 教学内容</h4>
          <div class="content-preview" v-html="renderMarkdown(lessonPreview.data.content)"></div>
        </div>
        
        <div class="preview-section" v-if="lessonPreview.data.code_example">
          <h4>💻 示例代码</h4>
          <pre class="code-preview"><code>{{ lessonPreview.data.code_example }}</code></pre>
        </div>
      </div>
    </el-dialog>
    
    <!-- 练习题预览对话框 -->
    <el-dialog v-model="exercisePreview.visible" title="练习题预览" width="700px" class="preview-dialog">
      <div class="exercise-preview" v-if="exercisePreview.data">
        <div class="preview-header">
          <h3>{{ exercisePreview.data.title }}</h3>
          <div class="meta">
            <el-tag :type="getExerciseTypeTag(exercisePreview.data.type)" size="small">
              {{ getExerciseTypeName(exercisePreview.data.type) }}
            </el-tag>
            <el-rate :model-value="exercisePreview.data.difficulty" disabled :max="3" size="small" />
            <span class="points">{{ exercisePreview.data.points }}分</span>
          </div>
        </div>
        
        <div class="preview-section" v-if="exercisePreview.data.description">
          <p class="description">{{ exercisePreview.data.description }}</p>
        </div>
        
        <!-- 选择题 -->
        <div class="preview-section" v-if="exercisePreview.data.type === 'choice'">
          <div class="options-preview">
            <div v-for="(opt, idx) in parseOptions(exercisePreview.data.options)" :key="idx" 
                 class="option-item" :class="{ correct: String.fromCharCode(65 + idx) === exercisePreview.data.answer }">
              <span class="option-key">{{ String.fromCharCode(65 + idx) }}.</span>
              <span class="option-text">{{ getOptionText(opt) }}</span>
              <el-icon v-if="String.fromCharCode(65 + idx) === exercisePreview.data.answer" class="check-icon"><Check /></el-icon>
            </div>
          </div>
        </div>
        
        <!-- 填空题 -->
        <div class="preview-section" v-if="exercisePreview.data.type === 'fill'">
          <div class="fill-answer">
            <span class="label">正确答案：</span>
            <code>{{ exercisePreview.data.answer }}</code>
          </div>
        </div>
        
        <!-- 编程题 -->
        <div class="preview-section" v-if="exercisePreview.data.type === 'code'">
          <div v-if="exercisePreview.data.initial_code" class="code-section">
            <h5>初始代码</h5>
            <pre class="code-preview"><code>{{ exercisePreview.data.initial_code }}</code></pre>
          </div>
          
          <div v-if="exercisePreview.data.test_cases?.length" class="test-cases-preview">
            <h5>测试用例</h5>
            <div v-for="(tc, idx) in exercisePreview.data.test_cases" :key="idx" class="test-case">
              <div class="tc-label">用例 {{ idx + 1 }}</div>
              <div class="tc-content">
                <div v-if="tc.input"><span>输入:</span> <code>{{ tc.input }}</code></div>
                <div><span>期望输出:</span> <code>{{ tc.expected_output || tc.expected }}</code></div>
              </div>
            </div>
          </div>
          
          <div v-if="exercisePreview.data.answer" class="code-section">
            <h5>参考答案</h5>
            <pre class="code-preview"><code>{{ exercisePreview.data.answer }}</code></pre>
          </div>
        </div>
        
        <!-- 提示和解析 -->
        <div class="preview-section hint-section" v-if="exercisePreview.data.hint || exercisePreview.data.solution">
          <el-collapse>
            <el-collapse-item v-if="exercisePreview.data.hint" title="💡 提示" name="hint">
              <p>{{ exercisePreview.data.hint }}</p>
            </el-collapse-item>
            <el-collapse-item v-if="exercisePreview.data.solution" title="📝 解析" name="solution">
              <p>{{ exercisePreview.data.solution }}</p>
            </el-collapse-item>
          </el-collapse>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { 
  Monitor, Reading, Document, Edit, User, Plus, Delete, Check 
} from '@element-plus/icons-vue'
import { adminApi } from '@/api/admin'
import { marked } from 'marked'

// 状态
const loading = ref(false)
const saving = ref(false)
const activeTab = ref('languages')
const lessonEditTab = ref('content')
const newKeyPoint = ref('')
const contentEditor = ref(null)

// 统计数据
const stats = reactive({
  totalLanguages: 0,
  totalCourses: 0,
  totalLessons: 0,
  totalExercises: 0,
  totalLearners: 0
})

// 数据列表
const languages = ref([])
const courses = ref([])
const allCourses = ref([])
const lessons = ref([])
const allLessons = ref([])
const exercises = ref([])

// 筛选条件
const courseFilter = reactive({ languageId: null })
const lessonFilter = reactive({ languageId: null, courseId: null })
const exerciseFilter = reactive({ languageId: null, courseId: null, lessonId: null, type: null })

// 计算属性 - 级联筛选
const filteredCourses = computed(() => {
  if (!lessonFilter.languageId) return []
  return allCourses.value.filter(c => c.language_id === lessonFilter.languageId)
})

const exerciseFilterCourses = computed(() => {
  if (!exerciseFilter.languageId) return []
  return allCourses.value.filter(c => c.language_id === exerciseFilter.languageId)
})

const exerciseFilterLessons = computed(() => {
  if (!exerciseFilter.courseId) return []
  return allLessons.value.filter(l => l.course_id === exerciseFilter.courseId)
})

// 对话框状态
const languageDialog = reactive({ visible: false, isEdit: false })
const courseDialog = reactive({ visible: false, isEdit: false })
const lessonDialog = reactive({ visible: false, isEdit: false })
const exerciseDialog = reactive({ visible: false, isEdit: false })
const lessonPreview = reactive({ visible: false, data: null })
const exercisePreview = reactive({ visible: false, data: null })

// 表单数据
const languageForm = reactive({
  id: null,
  name: '',
  slug: '',
  icon: '💻',
  color: '#409eff',
  difficulty: 1,
  sort_order: 0,
  description: ''
})

const courseForm = reactive({
  id: null,
  language_id: null,
  title: '',
  level: 'beginner',
  icon: '📖',
  sort_order: 0,
  description: ''
})

const lessonForm = reactive({
  id: null,
  course_id: null,
  title: '',
  estimated_time: 15,
  sort_order: 0,
  key_points: [''],
  content: '',
  code_example: ''
})

const exerciseForm = reactive({
  id: null,
  lesson_id: null,
  type: 'choice',
  title: '',
  description: '',
  options: ['', '', '', ''],
  answer: '',
  initial_code: '',
  test_cases: [{ input: '', expected_output: '' }],
  hint: '',
  solution: '',
  difficulty: 1,
  points: 10,
  sort_order: 0
})

// 辅助方法
const getLanguageName = (id) => languages.value.find(l => l.id === id)?.name || '-'
const getCourseName = (id) => allCourses.value.find(c => c.id === id)?.title || '-'

const getExerciseTypeName = (type) => {
  const map = { choice: '选择题', fill: '填空题', code: '编程题' }
  return map[type] || type
}

const getExerciseTypeTag = (type) => {
  const map = { choice: '', fill: 'warning', code: 'success' }
  return map[type] || ''
}

const getLevelName = (level) => {
  const map = { beginner: '入门', basic: '基础', advanced: '进阶', project: '实战' }
  return map[level] || level
}

// 渲染 Markdown
const renderMarkdown = (content) => {
  if (!content) return ''
  return marked(content)
}

// 解析选项
const parseOptions = (options) => {
  if (!options) return []
  if (typeof options === 'string') {
    try {
      return JSON.parse(options)
    } catch {
      return options.split(',')
    }
  }
  return options
}

// 获取选项文本
const getOptionText = (opt) => {
  if (typeof opt === 'string') return opt
  return opt.text || opt.content || opt.value || ''
}

// 级联筛选事件
const onLessonLanguageChange = () => {
  lessonFilter.courseId = null
  lessons.value = []
}

const onExerciseLanguageChange = () => {
  exerciseFilter.courseId = null
  exerciseFilter.lessonId = null
  exercises.value = []
}

const onExerciseCourseChange = () => {
  exerciseFilter.lessonId = null
  exercises.value = []
}

// 预览功能
const previewLesson = (lesson) => {
  lessonPreview.data = lesson
  lessonPreview.visible = true
}

const previewExercise = (exercise) => {
  exercisePreview.data = exercise
  exercisePreview.visible = true
}

// 知识要点管理
const addKeyPoint = () => {
  if (newKeyPoint.value.trim()) {
    lessonForm.key_points.push(newKeyPoint.value.trim())
    newKeyPoint.value = ''
  }
}

// Markdown 插入辅助
const insertMarkdown = (text) => {
  lessonForm.content += text
}

// API 调用
const fetchStats = async () => {
  try {
    const data = await adminApi.getProgrammingStats()
    Object.assign(stats, data)
  } catch (error) {
    console.error('获取统计数据失败:', error)
  }
}

const fetchLanguages = async () => {
  loading.value = true
  try {
    languages.value = await adminApi.getProgrammingLanguages()
  } catch (error) {
    ElMessage.error('获取语言列表失败')
  } finally {
    loading.value = false
  }
}

const fetchCourses = async () => {
  loading.value = true
  try {
    courses.value = await adminApi.getProgrammingCourses(courseFilter.languageId)
  } catch (error) {
    ElMessage.error('获取课程列表失败')
  } finally {
    loading.value = false
  }
}

const fetchAllCourses = async () => {
  try {
    allCourses.value = await adminApi.getProgrammingCourses()
  } catch (error) {
    console.error('获取所有课程失败:', error)
  }
}

const fetchLessons = async () => {
  if (!lessonFilter.courseId) {
    lessons.value = []
    return
  }
  loading.value = true
  try {
    lessons.value = await adminApi.getProgrammingLessons(lessonFilter.courseId)
  } catch (error) {
    ElMessage.error('获取章节列表失败')
  } finally {
    loading.value = false
  }
}

const fetchAllLessons = async () => {
  try {
    allLessons.value = await adminApi.getAllProgrammingLessons()
  } catch (error) {
    console.error('获取所有章节失败:', error)
  }
}

const fetchExercises = async () => {
  if (!exerciseFilter.lessonId) {
    exercises.value = []
    return
  }
  loading.value = true
  try {
    exercises.value = await adminApi.getProgrammingExercises(exerciseFilter.lessonId, exerciseFilter.type)
  } catch (error) {
    ElMessage.error('获取练习题列表失败')
  } finally {
    loading.value = false
  }
}

// 对话框操作
const showLanguageDialog = (item = null) => {
  languageDialog.isEdit = !!item
  if (item) {
    Object.assign(languageForm, item)
  } else {
    Object.assign(languageForm, {
      id: null, name: '', slug: '', icon: '💻', color: '#409eff',
      difficulty: 1, sort_order: 0, description: ''
    })
  }
  languageDialog.visible = true
}

const showCourseDialog = (item = null) => {
  courseDialog.isEdit = !!item
  if (item) {
    Object.assign(courseForm, item)
  } else {
    Object.assign(courseForm, {
      id: null, language_id: courseFilter.languageId, title: '',
      level: 'beginner', icon: '📖', sort_order: 0, description: ''
    })
  }
  courseDialog.visible = true
}

const showLessonDialog = (item = null) => {
  lessonDialog.isEdit = !!item
  if (item) {
    Object.assign(lessonForm, {
      ...item,
      key_points: item.key_points || ['']
    })
  } else {
    Object.assign(lessonForm, {
      id: null, course_id: lessonFilter.courseId, title: '',
      estimated_time: 15, sort_order: 0, key_points: [''], content: '', code_example: ''
    })
  }
  lessonDialog.visible = true
}

const showExerciseDialog = (item = null) => {
  exerciseDialog.isEdit = !!item
  if (item) {
    Object.assign(exerciseForm, {
      ...item,
      options: item.options || ['', '', '', ''],
      test_cases: item.test_cases || [{ input: '', expected_output: '' }]
    })
  } else {
    Object.assign(exerciseForm, {
      id: null, lesson_id: exerciseFilter.lessonId, type: 'choice',
      title: '', description: '', options: ['', '', '', ''], answer: '',
      initial_code: '', test_cases: [{ input: '', expected_output: '' }],
      hint: '', solution: '', difficulty: 1, points: 10, sort_order: 0
    })
  }
  exerciseDialog.visible = true
}

// 保存操作
const saveLanguage = async () => {
  if (!languageForm.name || !languageForm.slug) {
    ElMessage.warning('请填写必填项')
    return
  }
  saving.value = true
  try {
    if (languageDialog.isEdit) {
      await adminApi.updateProgrammingLanguage(languageForm.id, languageForm)
    } else {
      await adminApi.createProgrammingLanguage(languageForm)
    }
    ElMessage.success('保存成功')
    languageDialog.visible = false
    fetchLanguages()
    fetchStats()
  } catch (error) {
    ElMessage.error('保存失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    saving.value = false
  }
}

const saveCourse = async () => {
  if (!courseForm.language_id || !courseForm.title) {
    ElMessage.warning('请填写必填项')
    return
  }
  // 设置 level_name
  courseForm.level_name = getLevelName(courseForm.level)
  
  saving.value = true
  try {
    if (courseDialog.isEdit) {
      await adminApi.updateProgrammingCourse(courseForm.id, courseForm)
    } else {
      await adminApi.createProgrammingCourse(courseForm)
    }
    ElMessage.success('保存成功')
    courseDialog.visible = false
    fetchCourses()
    fetchAllCourses()
    fetchStats()
  } catch (error) {
    ElMessage.error('保存失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    saving.value = false
  }
}

const saveLesson = async () => {
  if (!lessonForm.title) {
    ElMessage.warning('请填写章节标题')
    return
  }
  // 过滤空的知识要点
  lessonForm.key_points = lessonForm.key_points.filter(p => p.trim())
  
  saving.value = true
  try {
    if (lessonDialog.isEdit) {
      await adminApi.updateProgrammingLesson(lessonForm.id, lessonForm)
    } else {
      await adminApi.createProgrammingLesson(lessonForm)
    }
    ElMessage.success('保存成功')
    lessonDialog.visible = false
    fetchLessons()
    fetchAllLessons()
    fetchStats()
  } catch (error) {
    ElMessage.error('保存失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    saving.value = false
  }
}

const saveExercise = async () => {
  if (!exerciseForm.title) {
    ElMessage.warning('请填写题目标题')
    return
  }
  
  // 处理选项格式
  if (exerciseForm.type === 'choice') {
    exerciseForm.options = exerciseForm.options.filter(o => o.trim())
    if (exerciseForm.options.length < 2) {
      ElMessage.warning('选择题至少需要2个选项')
      return
    }
  }
  
  // 处理测试用例
  if (exerciseForm.type === 'code') {
    exerciseForm.test_cases = exerciseForm.test_cases.filter(tc => tc.expected_output.trim())
    if (exerciseForm.test_cases.length === 0) {
      ElMessage.warning('编程题至少需要1个测试用例')
      return
    }
  }
  
  saving.value = true
  try {
    if (exerciseDialog.isEdit) {
      await adminApi.updateProgrammingExercise(exerciseForm.id, exerciseForm)
    } else {
      await adminApi.createProgrammingExercise(exerciseForm)
    }
    ElMessage.success('保存成功')
    exerciseDialog.visible = false
    fetchExercises()
    fetchStats()
  } catch (error) {
    ElMessage.error('保存失败: ' + (error.response?.data?.detail || error.message))
  } finally {
    saving.value = false
  }
}

// 状态切换
const toggleLanguageStatus = async (item) => {
  try {
    await adminApi.updateProgrammingLanguage(item.id, { is_active: !item.is_active })
    ElMessage.success(item.is_active ? '已禁用' : '已启用')
    fetchLanguages()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

const toggleCourseStatus = async (item) => {
  try {
    await adminApi.updateProgrammingCourse(item.id, { is_active: !item.is_active })
    ElMessage.success(item.is_active ? '已禁用' : '已启用')
    fetchCourses()
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

// 删除操作
const deleteLesson = async (item) => {
  await ElMessageBox.confirm('确定删除该章节？相关练习题也会被删除', '警告', { type: 'warning' })
  try {
    await adminApi.deleteProgrammingLesson(item.id)
    ElMessage.success('删除成功')
    fetchLessons()
    fetchStats()
  } catch (error) {
    ElMessage.error('删除失败')
  }
}

const deleteExercise = async (item) => {
  await ElMessageBox.confirm('确定删除该练习题？', '警告', { type: 'warning' })
  try {
    await adminApi.deleteProgrammingExercise(item.id)
    ElMessage.success('删除成功')
    fetchExercises()
    fetchStats()
  } catch (error) {
    ElMessage.error('删除失败')
  }
}

// 快捷操作
const manageLessons = (course) => {
  lessonFilter.courseId = course.id
  activeTab.value = 'lessons'
  fetchLessons()
}

const manageExercises = (lesson) => {
  exerciseFilter.lessonId = lesson.id
  activeTab.value = 'exercises'
  fetchExercises()
}

// 初始化
onMounted(() => {
  fetchStats()
  fetchLanguages()
  fetchAllCourses()
  fetchAllLessons()
  fetchCourses()
})
</script>

<style lang="scss" scoped>
.programming-management {
  padding: 20px;
}

.stats-cards {
  display: flex;
  gap: 20px;
  margin-bottom: 24px;
  flex-wrap: wrap;
}

.stat-card {
  flex: 1;
  min-width: 160px;
  background: white;
  border-radius: 12px;
  padding: 20px;
  display: flex;
  align-items: center;
  gap: 16px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
  
  .stat-icon {
    width: 50px;
    height: 50px;
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 24px;
    
    &.languages { background: #e8f5e9; color: #4caf50; }
    &.courses { background: #e3f2fd; color: #2196f3; }
    &.lessons { background: #fff3e0; color: #ff9800; }
    &.exercises { background: #f3e5f5; color: #9c27b0; }
    &.users { background: #fce4ec; color: #e91e63; }
  }
  
  .stat-value {
    font-size: 28px;
    font-weight: bold;
    color: #303133;
  }
  
  .stat-label {
    color: #909399;
    font-size: 14px;
  }
}

.management-tabs {
  background: white;
  border-radius: 12px;
  padding: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.05);
}

.tab-header {
  display: flex;
  justify-content: flex-end;
  margin-bottom: 16px;
}

.lang-icon {
  font-size: 24px;
}

.color-preview {
  width: 24px;
  height: 24px;
  border-radius: 4px;
}

.key-points-editor {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  align-items: center;
  
  .key-point-tag {
    border-radius: 6px;
  }
}

.lesson-edit-tabs {
  .editor-container {
    display: flex;
    gap: 16px;
    
    .editor-pane, .preview-pane {
      flex: 1;
      min-width: 0;
      
      .editor-header {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-bottom: 8px;
        font-weight: 500;
        color: #606266;
      }
    }
    
    .preview-pane {
      .markdown-preview {
        height: 280px;
        overflow-y: auto;
        padding: 12px;
        background: #f5f7fa;
        border-radius: 8px;
        font-size: 14px;
        line-height: 1.8;
        
        :deep(pre) {
          background: #282c34;
          color: #abb2bf;
          padding: 12px;
          border-radius: 6px;
          overflow-x: auto;
        }
        
        :deep(code) {
          font-family: 'Fira Code', monospace;
        }
        
        :deep(h1), :deep(h2), :deep(h3) {
          margin: 16px 0 8px;
        }
        
        :deep(ul), :deep(ol) {
          padding-left: 20px;
        }
      }
    }
  }
}

.code-textarea {
  :deep(textarea) {
    font-family: 'Fira Code', 'Monaco', 'Consolas', monospace;
    font-size: 14px;
    line-height: 1.6;
  }
}

.options-editor {
  .option-item {
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 8px;
    
    .option-key {
      font-weight: bold;
      min-width: 24px;
    }
    
    .el-input {
      flex: 1;
    }
  }
}

.test-cases-editor {
  .test-case-item {
    display: flex;
    gap: 12px;
    margin-bottom: 12px;
    padding: 12px;
    background: #f5f7fa;
    border-radius: 8px;
    
    .tc-row {
      flex: 1;
      display: flex;
      align-items: center;
      gap: 8px;
      
      span {
        min-width: 40px;
        font-weight: 500;
      }
    }
  }
}

// 预览对话框样式
.preview-dialog {
  .lesson-preview, .exercise-preview {
    .preview-header {
      margin-bottom: 20px;
      padding-bottom: 16px;
      border-bottom: 1px solid #ebeef5;
      
      h2, h3 {
        margin: 0 0 12px 0;
        color: #303133;
      }
      
      .meta {
        display: flex;
        align-items: center;
        gap: 12px;
        
        .points {
          color: #f56c6c;
          font-weight: bold;
        }
      }
    }
    
    .preview-section {
      margin-bottom: 20px;
      
      h4, h5 {
        margin: 0 0 12px 0;
        color: #606266;
        font-size: 14px;
      }
      
      .description {
        color: #606266;
        line-height: 1.8;
      }
    }
    
    .key-points-list {
      margin: 0;
      padding-left: 20px;
      
      li {
        margin-bottom: 8px;
        color: #606266;
      }
    }
    
    .content-preview {
      background: #f5f7fa;
      padding: 16px;
      border-radius: 8px;
      line-height: 1.8;
      
      :deep(pre) {
        background: #282c34;
        color: #abb2bf;
        padding: 16px;
        border-radius: 6px;
        overflow-x: auto;
      }
      
      :deep(code) {
        font-family: 'Fira Code', monospace;
      }
    }
    
    .code-preview {
      background: #282c34;
      color: #abb2bf;
      padding: 16px;
      border-radius: 8px;
      margin: 0;
      overflow-x: auto;
      font-family: 'Fira Code', monospace;
      font-size: 14px;
      line-height: 1.6;
    }
    
    .options-preview {
      .option-item {
        display: flex;
        align-items: center;
        padding: 12px 16px;
        margin-bottom: 8px;
        background: #f5f7fa;
        border-radius: 8px;
        border: 2px solid transparent;
        
        &.correct {
          background: #e1f3d8;
          border-color: #67c23a;
        }
        
        .option-key {
          font-weight: bold;
          min-width: 28px;
          color: #409eff;
        }
        
        .option-text {
          flex: 1;
        }
        
        .check-icon {
          color: #67c23a;
          font-size: 18px;
        }
      }
    }
    
    .fill-answer {
      background: #e1f3d8;
      padding: 12px 16px;
      border-radius: 8px;
      
      .label {
        color: #67c23a;
        font-weight: bold;
      }
      
      code {
        background: #fafafa;
        padding: 4px 8px;
        border-radius: 4px;
        font-family: 'Fira Code', monospace;
      }
    }
    
    .code-section {
      margin-bottom: 16px;
    }
    
    .test-cases-preview {
      .test-case {
        display: flex;
        gap: 12px;
        margin-bottom: 12px;
        padding: 12px;
        background: #f5f7fa;
        border-radius: 8px;
        
        .tc-label {
          min-width: 60px;
          font-weight: bold;
          color: #409eff;
        }
        
        .tc-content {
          flex: 1;
          
          div {
            margin-bottom: 4px;
            
            span {
              color: #909399;
              margin-right: 8px;
            }
            
            code {
              background: #fff;
              padding: 2px 6px;
              border-radius: 4px;
              font-family: 'Fira Code', monospace;
            }
          }
        }
      }
    }
    
    .hint-section {
      background: #f5f7fa;
      padding: 0;
      border-radius: 8px;
      
      :deep(.el-collapse) {
        border: none;
        
        .el-collapse-item__header {
          background: transparent;
          border: none;
          padding: 0 16px;
        }
        
        .el-collapse-item__wrap {
          border: none;
        }
        
        .el-collapse-item__content {
          padding: 0 16px 16px;
        }
      }
    }
  }
}
</style>
