<template>
  <div class="course-list-container">
    <!-- 顶部操作区 -->
    <div class="header-section">
      <div class="header-title">
        <h1>课程管理</h1>
        <p class="subtitle">管理您的所有教学课程，包括学生、成绩和分析</p>
      </div>
      <div class="header-actions">
         <el-button type="primary" size="large" @click="showCreateDialog" class="create-btn">
          <el-icon class="el-icon--left"><Plus /></el-icon>
          新建课程
        </el-button>
      </div>
    </div>
    
    <!-- 筛选和统计栏 -->
    <div class="filter-stat-bar">
      <div class="filter-group">
        <el-input
          v-model="searchKeyword"
          placeholder="搜索课程名称或代码..."
          clearable
          class="search-input"
          @clear="loadCourses"
          @keyup.enter="loadCourses"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        
        <el-select v-model="selectedSemester" placeholder="所有学期" clearable class="semester-select" @change="loadCourses">
          <el-option label="2025-2025-1" value="2025-2025-1" />
          <el-option label="2025-2025-2" value="2025-2025-2" />
          <el-option label="2023-2025-2" value="2023-2025-2" />
        </el-select>
        
        <el-switch
            v-model="showArchived"
            active-text="显示归档"
            inactive-text="只看活跃"
            @change="loadCourses"
            class="archive-switch"
        />
      </div>
      
      <div class="stat-group">
        <span class="stat-item">总课程: <strong>{{ courses.length }}</strong></span>
        <el-divider direction="vertical" />
        <span class="stat-item">总学生: <strong>{{ totalStudents }}</strong></span>
      </div>
    </div>
    
    <!-- 课程列表网格 -->
    <div class="course-grid" v-loading="loading">
      <!-- 新建课程卡片 -->
      <div class="course-card add-card" @click="showCreateDialog">
        <div class="add-content">
          <div class="icon-circle">
            <el-icon><Plus /></el-icon>
          </div>
          <span class="add-text">新建课程</span>
        </div>
      </div>

      <!-- 课程卡片 -->
      <div 
        v-for="course in courses" 
        :key="course.id" 
        class="course-card"
        @click="goToDetail(course)"
      >
        <div class="card-cover" :style="{ background: getGradient(course.id) }">
          <div class="course-semester-badge">{{ course.semester || '未设置学期' }}</div>
          <div class="course-icon-wrapper">
             <el-icon :size="28"><Reading /></el-icon>
          </div>
           <el-dropdown class="more-options" trigger="click" @command="handleCommand($event, course)">
            <el-button circle size="small" type="primary" plain @click.stop>
              <el-icon><MoreFilled /></el-icon>
            </el-button>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="edit"><el-icon><Edit /></el-icon>编辑信息</el-dropdown-item>
                <el-dropdown-item command="copyCode"><el-icon><CopyDocument /></el-icon>复制课程码</el-dropdown-item>
                <el-dropdown-item command="saveTemplate"><el-icon><Document /></el-icon>存为模板</el-dropdown-item>
                <el-dropdown-item command="archive" divided>
                   <el-icon><FolderOpened /></el-icon>{{ course.is_archived ? '取消归档' : '归档课程' }}
                </el-dropdown-item>
                <el-dropdown-item command="delete" style="color: #F56C6C;">
                  <el-icon><Delete /></el-icon>删除课程
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
        
        <div class="card-content">
          <div class="course-main-info">
            <h3 class="course-title" :title="course.name">{{ course.name }}</h3>
            <div class="course-code-tag">{{ course.code || '无课程码' }}</div>
          </div>
          
          <div class="course-meta-info">
            <div class="meta-item">
              <el-icon><User /></el-icon>
              <span>{{ course.student_count || 0 }} 学生</span>
            </div>
            <div class="meta-item">
              <el-icon><Notebook /></el-icon>
              <span>{{ course.credits || 0 }} 学分</span>
            </div>
          </div>
          
          <div class="action-grid">
             <el-tooltip content="学生管理" placement="top">
              <div class="action-btn" @click.stop="goToStudents(course)">
                <el-icon><UserFilled /></el-icon>
              </div>
             </el-tooltip>
             <el-tooltip content="成绩录入" placement="top">
              <div class="action-btn" @click.stop="goToGrades(course)">
                <el-icon><EditPen /></el-icon>
              </div>
             </el-tooltip>
             <el-tooltip content="学情分析" placement="top">
              <div class="action-btn" @click.stop="goToAnalysis(course)">
                <el-icon><TrendCharts /></el-icon>
              </div>
             </el-tooltip>
          </div>
        </div>
        
        <div class="archived-mask" v-if="course.is_archived">
           <el-tag type="info">已归档</el-tag>
        </div>
      </div>
    </div>
    
    <el-empty v-if="!courses.length && !loading" description="暂无课程，快去创建吧！" :image-size="120" />
    
    <!-- 新建/编辑课程对话框 -->
    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑课程' : '新建课程'"
      width="580px"
      destroy-on-close
      class="course-dialog"
    >
      <el-form
        ref="courseFormRef"
        :model="courseForm"
        :rules="courseRules"
        label-width="80px"
        status-icon
      >
        <el-form-item label="课程名称" prop="name">
          <el-input v-model="courseForm.name" placeholder="例如：Python程序设计" size="large" />
        </el-form-item>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="课程代码" prop="code">
              <el-input v-model="courseForm.code" placeholder="如：CS101" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
             <el-form-item label="学分" prop="credits">
              <el-input-number v-model="courseForm.credits" :min="0" :max="10" step="0.5" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item label="学期" prop="semester">
          <el-select v-model="courseForm.semester" placeholder="选择学期" style="width: 100%">
            <el-option label="2025-2025-1" value="2025-2025-1" />
            <el-option label="2025-2025-2" value="2025-2025-2" />
            <el-option label="2023-2025-2" value="2023-2025-2" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="课程描述" prop="description">
          <el-input
            v-model="courseForm.description"
            type="textarea"
            :rows="4"
            placeholder="简要介绍课程内容和目标..."
            resize="none"
          />
        </el-form-item>
        
        <el-divider content-position="left" v-if="!isEdit">初始化设置</el-divider>
        
        <el-form-item v-if="!isEdit" label="考核模板">
          <template #label>
              <div class="label-with-tooltip">
                考核模板
                <el-tooltip content="选择模板可直接应用预设的考核项目及权重配置" placement="top">
                  <el-icon><QuestionFilled /></el-icon>
                </el-tooltip>
              </div>
          </template>
          <el-select v-model="selectedTemplate" placeholder="选择已有模板（可选）" style="width: 100%" clearable>
            <el-option
              v-for="tpl in templates"
              :key="tpl.id"
              :label="tpl.name"
              :value="tpl.id"
            />
          </el-select>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" :loading="submitting" @click="submitCourse">
            {{ isEdit ? '保存修改' : '立即创建' }}
          </el-button>
        </div>
      </template>
    </el-dialog>
    
    <!-- 保存为模板对话框 -->
    <el-dialog v-model="templateDialogVisible" title="保存为考核模板" width="400px">
      <el-form :model="templateForm" label-width="80px">
        <el-form-item label="模板名称" required>
          <el-input v-model="templateForm.name" placeholder="请输入模板名称" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="templateForm.description" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="templateDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveAsTemplate">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Plus, Search, Reading, User, Calendar, UserFilled,
  EditPen, TrendCharts, MoreFilled, Edit, FolderOpened,
  Document, Delete, CopyDocument, Notebook, QuestionFilled
} from '@element-plus/icons-vue'
import { getCourses, createCourse, updateCourse, deleteCourse } from '@/api/course'
import { getTemplates, createTemplateFromCourse, applyTemplate } from '@/api/template'

const router = useRouter()

const courses = ref([])
const templates = ref([])
const loading = ref(false)
const searchKeyword = ref('')
const selectedSemester = ref('')
const showArchived = ref(false)

const totalStudents = computed(() => {
  return courses.value.reduce((sum, course) => sum + (course.student_count || 0), 0)
})

// 对话框相关
const dialogVisible = ref(false)
const isEdit = ref(false)
const submitting = ref(false)
const courseFormRef = ref(null)
const selectedTemplate = ref(null)
const currentCourse = ref(null)

const courseForm = reactive({
  name: '',
  code: '',
  semester: '2025-2025-1',
  credits: 0,
  description: ''
})

const courseRules = {
  name: [{ required: true, message: '请输入课程名称', trigger: 'blur' }]
}

// 模板对话框
const templateDialogVisible = ref(false)
const templateForm = reactive({
  name: '',
  description: ''
})

// 颜色渐变
const gradients = [
  'linear-gradient(135deg, #409EFF 0%, #66b1ff 100%)',
  'linear-gradient(135deg, #67C23A 0%, #85ce61 100%)',
  'linear-gradient(135deg, #E6A23C 0%, #ebb563 100%)',
  'linear-gradient(135deg, #F56C6C 0%, #f78989 100%)',
  'linear-gradient(135deg, #909399 0%, #a6a9ad 100%)',
  'linear-gradient(135deg, #6366f1 0%, #818cf8 100%)'
]

function getGradient(id) {
  return gradients[id % gradients.length]
}

async function loadCourses() {
  loading.value = true
  try {
    const res = await getCourses({
      keyword: searchKeyword.value,
      semester: selectedSemester.value,
      is_archived: showArchived.value ? null : false
    })
    if (res.code === 200) {
      courses.value = res.data.list
    }
  } catch (error) {
    console.error('加载课程失败', error)
  } finally {
    loading.value = false
  }
}

async function loadTemplates() {
  try {
    const res = await getTemplates()
    if (res.code === 200) {
      templates.value = res.data
    }
  } catch (error) {
    console.error('加载模板失败', error)
  }
}

function showCreateDialog() {
  isEdit.value = false
  Object.assign(courseForm, {
    name: '',
    code: '',
    semester: '2025-2025-1',
    credits: 0,
    description: ''
  })
  selectedTemplate.value = null
  dialogVisible.value = true
}

function showEditDialog(course) {
  isEdit.value = true
  currentCourse.value = course
  Object.assign(courseForm, {
    name: course.name,
    code: course.code,
    semester: course.semester,
    credits: course.credits,
    description: course.description
  })
  dialogVisible.value = true
}

async function submitCourse() {
  if (!courseFormRef.value) return
  
  await courseFormRef.value.validate(async (valid) => {
    if (!valid) return
    
    submitting.value = true
    try {
      if (isEdit.value) {
        const res = await updateCourse(currentCourse.value.id, courseForm)
        if (res.code === 200) {
          ElMessage.success('课程更新成功')
          dialogVisible.value = false
          loadCourses()
        }
      } else {
        const res = await createCourse(courseForm)
        if (res.code === 200) {
          ElMessage.success('课程创建成功')
          
          // 如果选择了模板，应用模板
          if (selectedTemplate.value) {
            await applyTemplate(selectedTemplate.value, res.data.id)
            ElMessage.success('已应用考核模板')
          }
          
          dialogVisible.value = false
          loadCourses()
          
          // 跳转到课程详情
          router.push(`/courses/${res.data.id}`)
        }
      }
    } catch (error) {
      ElMessage.error('操作失败')
    } finally {
      submitting.value = false
    }
  })
}

async function handleCommand(command, course) {
  switch (command) {
    case 'edit':
      showEditDialog(course)
      break
    case 'copyCode':
        if(course.code){
            navigator.clipboard.writeText(course.code).then(() => {
                ElMessage.success('课程码已复制')
            })
        } else {
            ElMessage.warning('暂无课程码')
        }
      break
    case 'archive':
      try {
        await updateCourse(course.id, { is_archived: !course.is_archived })
        ElMessage.success(course.is_archived ? '已取消归档' : '已归档')
        loadCourses()
      } catch (error) {
        ElMessage.error('操作失败')
      }
      break
    case 'saveTemplate':
      currentCourse.value = course
      templateForm.name = `${course.name}的考核模板`
      templateForm.description = ''
      templateDialogVisible.value = true
      break
    case 'delete':
      ElMessageBox.confirm('删除课程将同时删除所有相关数据，确定删除？', '警告', {
        confirmButtonText: '确定删除',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(async () => {
        try {
          await deleteCourse(course.id)
          ElMessage.success('课程已删除')
          loadCourses()
        } catch (error) {
          ElMessage.error('删除失败')
        }
      })
      break
  }
}

async function saveAsTemplate() {
  if (!templateForm.name) {
    ElMessage.warning('请输入模板名称')
    return
  }
  
  try {
    await createTemplateFromCourse(currentCourse.value.id, templateForm.name, templateForm.description)
    ElMessage.success('模板保存成功')
    templateDialogVisible.value = false
    loadTemplates()
  } catch (error) {
    ElMessage.error('保存失败')
  }
}

function goToDetail(course) {
  router.push(`/courses/${course.id}`)
}

function goToStudents(course) {
  router.push(`/courses/${course.id}/students`)
}

function goToGrades(course) {
  router.push(`/courses/${course.id}/grades`)
}

function goToAnalysis(course) {
  router.push(`/courses/${course.id}/analysis`)
}

onMounted(() => {
  loadCourses()
  loadTemplates()
})
</script>

<style lang="scss" scoped>
.course-list-container {
  min-height: calc(100vh - 80px);
  max-width: 1400px;
  margin: 0 auto;
  width: 100%;
  padding: 0;
  box-sizing: border-box;
  
  // 响应式修复
  @media (max-width: 1400px) {
    max-width: 100%;
    padding: 0 10px;
  }
  
  @media (max-width: 768px) {
    padding: 0 5px;
  }
}

.header-section {
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
  margin-bottom: 24px;
  
  .header-title {
    h1 {
      font-size: 24px;
      font-weight: 600;
      color: #303133;
      margin: 0 0 8px 0;
    }
    
    .subtitle {
      color: #909399;
      margin: 0;
      font-size: 14px;
    }
  }
  
  .create-btn {
    border-radius: 8px;
    padding: 12px 24px;
    font-weight: 500;
  }
}

.filter-stat-bar {
  background: #fff;
  border-radius: 12px;
  padding: 16px 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
  margin-bottom: 24px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  flex-wrap: wrap;
  gap: 16px;
  box-sizing: border-box;
  
  .filter-group {
    display: flex;
    gap: 16px;
    align-items: center;
    flex-wrap: wrap;
    flex: 1;
    min-width: 0;
    
    .search-input {
      width: 280px;
      min-width: 200px;
      flex-shrink: 0;
    }
    
    .semester-select {
      width: 160px;
      flex-shrink: 0;
    }
    
    .archive-switch {
      flex-shrink: 0;
    }
    
    @media (max-width: 768px) {
      width: 100%;
      
      .search-input {
        width: 100%;
        min-width: 0;
      }
      
      .semester-select {
        flex: 1;
        min-width: 0;
      }
    }
  }
  
  .stat-group {
    display: flex;
    align-items: center;
    gap: 16px;
    color: #606266;
    font-size: 14px;
    
    strong {
      color: #303133;
      margin-left: 4px;
    }
  }
}

.course-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 24px;
  width: 100%;
  box-sizing: border-box;
  
  @media (max-width: 768px) {
    grid-template-columns: 1fr;
    gap: 16px;
  }
  
  @media (min-width: 769px) and (max-width: 1200px) {
    grid-template-columns: repeat(auto-fill, minmax(250px, 1fr));
    gap: 20px;
  }
  
  .course-card {
    background: #fff;
    border-radius: 12px;
    overflow: hidden;
    height: 280px;
    display: flex;
    flex-direction: column;
    box-shadow: 0 4px 12px rgba(0, 0, 0, 0.04);
    transition: all 0.3s ease;
    cursor: pointer;
    position: relative;
    
    &:hover {
      transform: translateY(-4px);
      box-shadow: 0 12px 24px rgba(0, 0, 0, 0.1);
      
      .course-title {
        color: #409EFF;
      }
      
      .add-content {
        .icon-circle {
          background: #409EFF;
          color: #fff;
        }
        .add-text {
          color: #409EFF;
        }
      }
    }
    
    .card-cover {
      height: 100px;
      position: relative;
      padding: 16px;
      
      .course-semester-badge {
        background: rgba(0, 0, 0, 0.2);
        color: #fff;
        font-size: 12px;
        padding: 4px 8px;
        border-radius: 4px;
        display: inline-block;
        backdrop-filter: blur(4px);
      }
      
      .more-options {
        position: absolute;
        top: 16px;
        right: 16px;
        opacity: 0.9;
        z-index: 10;
        
        :deep(.el-button) {
          background: rgba(255, 255, 255, 0.3);
          border: none;
          color: #fff;
          
          &:hover {
            background: rgba(255, 255, 255, 0.5);
          }
        }
      }
      
      .course-icon-wrapper {
        position: absolute;
        bottom: -24px;
        left: 20px;
        width: 48px;
        height: 48px;
        background: #fff;
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
        color: #409EFF;
      }
    }
    
    .card-content {
      flex: 1;
      padding: 32px 20px 20px 20px;
      display: flex;
      flex-direction: column;
      
      .course-main-info {
        margin-bottom: 16px;
        
        .course-title {
          font-size: 18px;
          font-weight: 600;
          color: #303133;
          margin: 0 0 8px 0;
          white-space: nowrap;
          overflow: hidden;
          text-overflow: ellipsis;
          transition: color 0.3s;
        }
        
        .course-code-tag {
          font-size: 12px;
          color: #909399;
          font-family: monospace;
          background: #f5f7fa;
          padding: 2px 8px;
          border-radius: 4px;
          display: inline-block;
        }
      }
      
      .course-meta-info {
        display: flex;
        gap: 16px;
        margin-bottom: 20px;
        
        .meta-item {
          display: flex;
          align-items: center;
          gap: 6px;
          color: #606266;
          font-size: 13px;
        }
      }
      
      .action-grid {
        margin-top: auto;
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 12px;
        border-top: 1px solid #f0f2f5;
        padding-top: 16px;
        
        .action-btn {
          height: 36px;
          display: flex;
          align-items: center;
          justify-content: center;
          border-radius: 6px;
          background: #f5f7fa;
          color: #606266;
          transition: all 0.2s;
          
          &:hover {
            background: #ecf5ff;
            color: #409EFF;
          }
        }
      }
    }
    
    .archived-mask {
      position: absolute;
      top: 0;
      left: 0;
      width: 100%;
      height: 100%;
      background: rgba(255, 255, 255, 0.6);
      z-index: 10;
      display: flex;
      justify-content: center;
      align-items: center;
      backdrop-filter: blur(1px);
    }
    
    &.add-card {
      border: 2px dashed #e4e7ed;
      background: transparent;
      box-shadow: none;
      
      .add-content {
        height: 100%;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        gap: 16px;
        
        .icon-circle {
          width: 56px;
          height: 56px;
          border-radius: 50%;
          background: #f0f2f5;
          display: flex;
          align-items: center;
          justify-content: center;
          color: #909399;
          font-size: 24px;
          transition: all 0.3s;
        }
        
        .add-text {
          font-weight: 500;
          color: #909399;
          font-size: 16px;
          transition: all 0.3s;
        }
      }
    }
  }
}

.label-with-tooltip {
    display: flex;
    align-items: center;
    gap: 4px;
}
</style>
