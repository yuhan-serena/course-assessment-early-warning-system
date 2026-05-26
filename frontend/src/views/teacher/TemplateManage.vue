<template>
  <div class="template-manage-container">
    <div class="card">
      <div class="card-header">
        <span class="title">考核模板管理</span>
        <el-button type="primary" @click="showCreateDialog">
          <el-icon><Plus /></el-icon>新建模板
        </el-button>
      </div>
      
      <div class="template-grid">
        <div
          v-for="template in templates"
          :key="template.id"
          class="template-card"
        >
          <div class="template-header">
            <el-icon :size="32" color="#409EFF"><Document /></el-icon>
          </div>
          <div class="template-body">
            <h3 class="template-name">{{ template.name }}</h3>
            <p class="template-desc">{{ template.description || '暂无描述' }}</p>
            
            <div class="template-items">
              <div
                v-for="(item, index) in template.items_config"
                :key="index"
                class="item-tag"
              >
                {{ item.name }} ({{ item.weight }}%)
              </div>
            </div>
          </div>
          <div class="template-footer">
            <el-button size="small" type="primary" @click="applyToNewCourse(template)">
              应用到新课程
            </el-button>
            <el-button size="small" type="danger" link @click="handleDelete(template)">
              删除
            </el-button>
          </div>
        </div>
        
        <div class="template-card add-card" @click="showCreateDialog">
          <el-icon :size="48" color="#c0c4cc"><Plus /></el-icon>
          <span>新建模板</span>
        </div>
      </div>
      
      <el-empty v-if="!templates.length" description="暂无考核模板" />
    </div>
    
    <!-- 创建模板对话框 -->
    <el-dialog v-model="dialogVisible" title="新建考核模板" width="600px" destroy-on-close>
      <el-form :model="templateForm" label-width="100px">
        <el-form-item label="模板名称" required>
          <el-input v-model="templateForm.name" placeholder="请输入模板名称" />
        </el-form-item>
        
        <el-form-item label="描述">
          <el-input v-model="templateForm.description" type="textarea" :rows="2" />
        </el-form-item>
        
        <el-form-item label="考核项目">
          <div class="items-editor">
            <div
              v-for="(item, index) in templateForm.items_config"
              :key="index"
              class="item-row"
            >
              <el-input v-model="item.name" placeholder="项目名称" style="width: 150px" />
              <el-select v-model="item.type" placeholder="类型" style="width: 100px">
                <el-option label="考勤" value="attendance" />
                <el-option label="作业" value="homework" />
                <el-option label="实验" value="lab" />
                <el-option label="考试" value="exam" />
                <el-option label="项目" value="project" />
              </el-select>
              <el-input-number v-model="item.weight" :min="0" :max="100" placeholder="权重" style="width: 100px" />
              <span>%</span>
              <el-button type="danger" link @click="removeItem(index)">
                <el-icon><Delete /></el-icon>
              </el-button>
            </div>
            
            <el-button type="primary" link @click="addItem">
              <el-icon><Plus /></el-icon>添加项目
            </el-button>
            
            <div class="weight-total" :class="{ warning: totalWeight !== 100 }">
              权重总计: {{ totalWeight }}%
              <span v-if="totalWeight !== 100">(需要等于100%)</span>
            </div>
          </div>
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitTemplate" :disabled="totalWeight !== 100">
          创建模板
        </el-button>
      </template>
    </el-dialog>
    
    <!-- 应用模板对话框 -->
    <el-dialog v-model="applyDialogVisible" title="应用模板到课程" width="400px">
      <el-form label-width="80px">
        <el-form-item label="选择课程">
          <el-select v-model="selectedCourse" placeholder="请选择" style="width: 100%">
            <el-option
              v-for="course in courses"
              :key="course.id"
              :label="course.name"
              :value="course.id"
            />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="applyDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="confirmApply">应用</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Document, Delete } from '@element-plus/icons-vue'
import { getCourses } from '@/api/course'
import { getTemplates, createTemplate, deleteTemplate, applyTemplate } from '@/api/template'

const router = useRouter()

const templates = ref([])
const courses = ref([])
const dialogVisible = ref(false)
const applyDialogVisible = ref(false)
const selectedCourse = ref(null)
const currentTemplate = ref(null)

const templateForm = reactive({
  name: '',
  description: '',
  items_config: [
    { name: '平时作业', type: 'homework', weight: 20 },
    { name: '期末考试', type: 'exam', weight: 80 }
  ]
})

const totalWeight = computed(() => {
  return templateForm.items_config.reduce((sum, item) => sum + (item.weight || 0), 0)
})

async function loadTemplates() {
  const res = await getTemplates()
  if (res.code === 200) {
    templates.value = res.data
  }
}

async function loadCourses() {
  const res = await getCourses({})
  if (res.code === 200) {
    courses.value = res.data.list
  }
}

function showCreateDialog() {
  Object.assign(templateForm, {
    name: '',
    description: '',
    items_config: [
      { name: '平时作业', type: 'homework', weight: 20 },
      { name: '期末考试', type: 'exam', weight: 80 }
    ]
  })
  dialogVisible.value = true
}

function addItem() {
  templateForm.items_config.push({ name: '', type: 'homework', weight: 0 })
}

function removeItem(index) {
  templateForm.items_config.splice(index, 1)
}

async function submitTemplate() {
  if (!templateForm.name) {
    ElMessage.warning('请输入模板名称')
    return
  }
  
  try {
    await createTemplate(templateForm)
    ElMessage.success('模板创建成功')
    dialogVisible.value = false
    loadTemplates()
  } catch (error) {
    ElMessage.error('创建失败')
  }
}

function applyToNewCourse(template) {
  currentTemplate.value = template
  selectedCourse.value = null
  applyDialogVisible.value = true
}

async function confirmApply() {
  if (!selectedCourse.value) {
    ElMessage.warning('请选择课程')
    return
  }
  
  try {
    await applyTemplate(currentTemplate.value.id, selectedCourse.value)
    ElMessage.success('模板应用成功')
    applyDialogVisible.value = false
    router.push(`/courses/${selectedCourse.value}`)
  } catch (error) {
    ElMessage.error('应用失败')
  }
}

async function handleDelete(template) {
  ElMessageBox.confirm('确定删除该模板？', '提示', { type: 'warning' })
    .then(async () => {
      try {
        await deleteTemplate(template.id)
        ElMessage.success('已删除')
        loadTemplates()
      } catch (error) {
        ElMessage.error('删除失败')
      }
    })
}

onMounted(() => {
  loadTemplates()
  loadCourses()
})
</script>

<style lang="scss" scoped>
.template-manage-container {
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
  overflow-x: hidden;
  
  .template-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
    gap: 20px;
  }
  
  .template-card {
    background: #fff;
    border: 1px solid #ebeef5;
    border-radius: 12px;
    overflow: hidden;
    transition: all 0.3s;
    
    &:hover {
      box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
    }
    
    .template-header {
      height: 80px;
      background: linear-gradient(135deg, #f5f7fa 0%, #e4e7ed 100%);
      display: flex;
      align-items: center;
      justify-content: center;
    }
    
    .template-body {
      padding: 20px;
      
      .template-name {
        font-size: 16px;
        font-weight: 600;
        color: #303133;
        margin-bottom: 8px;
      }
      
      .template-desc {
        font-size: 13px;
        color: #909399;
        margin-bottom: 16px;
      }
      
      .template-items {
        display: flex;
        flex-wrap: wrap;
        gap: 8px;
        
        .item-tag {
          padding: 4px 10px;
          background: #ecf5ff;
          color: #409EFF;
          border-radius: 4px;
          font-size: 12px;
        }
      }
    }
    
    .template-footer {
      padding: 12px 20px;
      border-top: 1px solid #f0f2f5;
      display: flex;
      justify-content: space-between;
    }
    
    &.add-card {
      min-height: 220px;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      gap: 12px;
      border: 2px dashed #dcdfe6;
      cursor: pointer;
      
      span {
        color: #909399;
      }
      
      &:hover {
        border-color: #409EFF;
        background: #ecf5ff;
      }
    }
  }
}

.items-editor {
  .item-row {
    display: flex;
    align-items: center;
    gap: 12px;
    margin-bottom: 12px;
  }
  
  .weight-total {
    margin-top: 12px;
    font-size: 14px;
    color: #67C23A;
    
    &.warning {
      color: #E6A23C;
    }
  }
}
</style>
