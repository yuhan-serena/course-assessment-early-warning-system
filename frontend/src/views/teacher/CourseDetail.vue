<template>
  <div class="course-detail-container">
    <!-- 课程信息头部 -->
    <div class="course-header-card" :style="{ background: headerGradient }">
      <div class="header-content">
        <div class="course-info">
          <h1 class="course-name">{{ course.name }}</h1>
          <p class="course-meta">
            <span v-if="course.code">{{ course.code }}</span>
            <span>{{ course.semester || '未设置学期' }}</span>
            <span>{{ course.student_count || 0 }} 名学生</span>
          </p>
        </div>
        <div class="header-actions">
          <el-button @click="$router.push(`/courses/${courseId}/students`)">
            <el-icon><User /></el-icon>学生管理
          </el-button>
          <el-button @click="$router.push(`/courses/${courseId}/grades`)">
            <el-icon><EditPen /></el-icon>成绩录入
          </el-button>
          <el-button type="primary" @click="$router.push(`/courses/${courseId}/analysis`)">
            <el-icon><TrendCharts /></el-icon>学情分析
          </el-button>
        </div>
      </div>
    </div>
    
    <!-- 考核项目设置 -->
    <div class="card assessment-card">
      <div class="card-header">
        <span class="title">考核项目设置</span>
        <div class="header-actions">
          <el-tag :type="totalWeight === 100 ? 'success' : 'warning'">
            当前权重: {{ totalWeight }}%
          </el-tag>
          <el-button type="primary" @click="showAddDialog">
            <el-icon><Plus /></el-icon>添加考核项
          </el-button>
        </div>
      </div>
      
      <div class="weight-warning" v-if="totalWeight !== 100">
        <el-alert
          :title="`权重总和为 ${totalWeight}%，${totalWeight < 100 ? '还需添加 ' + (100 - totalWeight) + '%' : '超出 ' + (totalWeight - 100) + '%'}`"
          :type="totalWeight < 100 ? 'warning' : 'error'"
          show-icon
          :closable="false"
        />
      </div>
      
      <el-table :data="assessmentItems" stripe>
        <el-table-column type="index" label="序号" width="60" />
        <el-table-column prop="name" label="考核项目" min-width="150">
          <template #default="{ row }">
            <div class="item-name">
              <el-tag :type="getItemTypeTag(row.type)" size="small">{{ getItemTypeLabel(row.type) }}</el-tag>
              <span>{{ row.name }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="weight" label="权重" width="120">
          <template #default="{ row }">
            <el-progress
              :percentage="row.weight"
              :stroke-width="10"
              :color="getWeightColor(row.weight)"
            />
          </template>
        </el-table-column>
        <el-table-column prop="max_score" label="满分" width="80" />
        <el-table-column prop="target_score" label="目标分" width="100">
          <template #default="{ row }">
            {{ row.target_score || '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link @click="editItem(row)">编辑</el-button>
            <el-button type="danger" link @click="deleteItem(row)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
    
    <!-- 快速统计 -->
    <el-row :gutter="20">
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card" style="background: linear-gradient(135deg, #409EFF 0%, #66b1ff 100%)">
          <div class="stat-content">
            <div class="stat-value">{{ course.student_count || 0 }}</div>
            <div class="stat-label">学生人数</div>
          </div>
          <div class="stat-icon">
            <el-icon :size="48"><User /></el-icon>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card" style="background: linear-gradient(135deg, #67C23A 0%, #85ce61 100%)">
          <div class="stat-content">
            <div class="stat-value">{{ assessmentItems.length }}</div>
            <div class="stat-label">考核项目</div>
          </div>
          <div class="stat-icon">
            <el-icon :size="48"><List /></el-icon>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card" style="background: linear-gradient(135deg, #E6A23C 0%, #ebb563 100%)">
          <div class="stat-content">
            <div class="stat-value">{{ course.credits || 0 }}</div>
            <div class="stat-label">课程学分</div>
          </div>
          <div class="stat-icon">
            <el-icon :size="48"><Medal /></el-icon>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card" style="background: linear-gradient(135deg, #909399 0%, #a6a9ad 100%)">
          <div class="stat-content">
            <div class="stat-value">{{ totalWeight }}%</div>
            <div class="stat-label">权重总计</div>
          </div>
          <div class="stat-icon">
            <el-icon :size="48"><PieChart /></el-icon>
          </div>
        </div>
      </el-col>
    </el-row>
    
    <!-- 添加/编辑考核项对话框 -->
    <el-dialog
      v-model="itemDialogVisible"
      :title="isEditItem ? '编辑考核项目' : '添加考核项目'"
      width="500px"
      destroy-on-close
    >
      <el-form ref="itemFormRef" :model="itemForm" :rules="itemRules" label-width="100px">
        <el-form-item label="项目名称" prop="name">
          <el-input v-model="itemForm.name" placeholder="如：平时作业、期末考试" />
        </el-form-item>
        
        <el-form-item label="考核类型" prop="type">
          <el-select v-model="itemForm.type" placeholder="选择类型" style="width: 100%">
            <el-option label="考勤" value="attendance" />
            <el-option label="作业" value="homework" />
            <el-option label="实验" value="lab" />
            <el-option label="测验" value="quiz" />
            <el-option label="项目" value="project" />
            <el-option label="考试" value="exam" />
            <el-option label="答辩" value="presentation" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        
        <el-form-item label="权重(%)" prop="weight">
          <el-slider v-model="itemForm.weight" :min="0" :max="100" show-input />
        </el-form-item>
        
        <el-form-item label="满分" prop="max_score">
          <el-input-number v-model="itemForm.max_score" :min="1" :max="1000" />
        </el-form-item>
        
        <el-form-item label="目标分数">
          <el-input-number v-model="itemForm.target_score" :min="0" :max="itemForm.max_score" />
          <div class="form-tip">设置目标分数后可进行达成度分析</div>
        </el-form-item>
        
        <el-form-item label="描述">
          <el-input v-model="itemForm.description" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="itemDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitItem">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  User, EditPen, TrendCharts, Plus, List, Medal, PieChart
} from '@element-plus/icons-vue'
import { getCourseDetail } from '@/api/course'
import { getCourseAssessments, createAssessment, updateAssessment, deleteAssessment } from '@/api/assessment'

const route = useRoute()
const courseId = route.params.id

const course = ref({})
const assessmentItems = ref([])

const headerGradient = 'linear-gradient(135deg, #409EFF 0%, #66b1ff 50%, #a0cfff 100%)'

const totalWeight = computed(() => {
  return assessmentItems.value.reduce((sum, item) => sum + item.weight, 0)
})

// 考核项对话框
const itemDialogVisible = ref(false)
const isEditItem = ref(false)
const currentItem = ref(null)
const itemFormRef = ref(null)

const itemForm = reactive({
  name: '',
  type: '',
  weight: 20,
  max_score: 100,
  target_score: null,
  description: ''
})

const itemRules = {
  name: [{ required: true, message: '请输入项目名称', trigger: 'blur' }],
  weight: [{ required: true, message: '请设置权重', trigger: 'change' }]
}

const typeMap = {
  attendance: { label: '考勤', tag: '' },
  homework: { label: '作业', tag: 'success' },
  lab: { label: '实验', tag: 'warning' },
  quiz: { label: '测验', tag: 'info' },
  project: { label: '项目', tag: 'danger' },
  exam: { label: '考试', tag: '' },
  presentation: { label: '答辩', tag: 'warning' },
  other: { label: '其他', tag: 'info' }
}

function getItemTypeLabel(type) {
  return typeMap[type]?.label || '其他'
}

function getItemTypeTag(type) {
  return typeMap[type]?.tag || 'info'
}

function getWeightColor(weight) {
  if (weight >= 40) return '#F56C6C'
  if (weight >= 30) return '#E6A23C'
  if (weight >= 20) return '#409EFF'
  return '#67C23A'
}

async function loadCourseDetail() {
  try {
    const res = await getCourseDetail(courseId)
    if (res.code === 200) {
      course.value = res.data
    }
  } catch (error) {
    console.error('加载课程详情失败', error)
  }
}

async function loadAssessments() {
  try {
    const res = await getCourseAssessments(courseId)
    if (res.code === 200) {
      assessmentItems.value = res.data.list
    }
  } catch (error) {
    console.error('加载考核项目失败', error)
  }
}

function showAddDialog() {
  isEditItem.value = false
  Object.assign(itemForm, {
    name: '',
    type: '',
    weight: 20,
    max_score: 100,
    target_score: null,
    description: ''
  })
  itemDialogVisible.value = true
}

function editItem(item) {
  isEditItem.value = true
  currentItem.value = item
  Object.assign(itemForm, {
    name: item.name,
    type: item.type,
    weight: item.weight,
    max_score: item.max_score,
    target_score: item.target_score,
    description: item.description
  })
  itemDialogVisible.value = true
}

async function submitItem() {
  if (!itemFormRef.value) return
  
  await itemFormRef.value.validate(async (valid) => {
    if (!valid) return
    
    try {
      if (isEditItem.value) {
        await updateAssessment(currentItem.value.id, itemForm)
        ElMessage.success('考核项目已更新')
      } else {
        await createAssessment({ ...itemForm, course_id: parseInt(courseId) })
        ElMessage.success('考核项目已添加')
      }
      itemDialogVisible.value = false
      loadAssessments()
    } catch (error) {
      ElMessage.error('操作失败')
    }
  })
}

function deleteItem(item) {
  ElMessageBox.confirm(`确定删除考核项目"${item.name}"吗？相关成绩也会被删除。`, '警告', {
    confirmButtonText: '确定删除',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await deleteAssessment(item.id)
      ElMessage.success('已删除')
      loadAssessments()
    } catch (error) {
      ElMessage.error('删除失败')
    }
  })
}

onMounted(() => {
  loadCourseDetail()
  loadAssessments()
})
</script>

<style lang="scss" scoped>
.course-detail-container {
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
  overflow-x: hidden;
  
  .course-header-card {
    border-radius: 16px;
    padding: 30px 40px;
    color: #fff;
    margin-bottom: 20px;
    
    .header-content {
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 20px;
    }
    
    .course-info {
      .course-name {
        font-size: 28px;
        font-weight: 700;
        margin-bottom: 8px;
      }
      
      .course-meta {
        display: flex;
        gap: 20px;
        font-size: 14px;
        opacity: 0.9;
        
        span {
          display: flex;
          align-items: center;
          gap: 4px;
        }
      }
    }
    
    .header-actions {
      display: flex;
      gap: 12px;
    }
  }
  
  .assessment-card {
    margin-bottom: 20px;
    
    .weight-warning {
      margin-bottom: 16px;
    }
    
    .item-name {
      display: flex;
      align-items: center;
      gap: 8px;
    }
  }
  
  .stat-card {
    border-radius: 12px;
    padding: 24px;
    color: #fff;
    display: flex;
    justify-content: space-between;
    align-items: center;
    position: relative;
    overflow: hidden;
    margin-bottom: 20px;
    
    &::before {
      content: '';
      position: absolute;
      top: -30%;
      right: -20%;
      width: 150px;
      height: 150px;
      background: rgba(255, 255, 255, 0.1);
      border-radius: 50%;
    }
    
    .stat-content {
      position: relative;
      z-index: 1;
      
      .stat-value {
        font-size: 32px;
        font-weight: 700;
        margin-bottom: 4px;
      }
      
      .stat-label {
        font-size: 14px;
        opacity: 0.9;
      }
    }
    
    .stat-icon {
      opacity: 0.4;
    }
  }
}

.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}
</style>
