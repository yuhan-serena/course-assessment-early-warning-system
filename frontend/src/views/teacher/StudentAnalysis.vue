<template>
  <div class="student-analysis-container">
    <!-- 返回按钮 -->
    <div class="back-bar">
      <el-button @click="goBack" :icon="ArrowLeft">返回学生列表</el-button>
    </div>
    
    <!-- 学生信息头部 -->
    <div class="student-header-card">
      <div class="header-content">
        <div class="student-avatar">
          {{ studentInfo.name?.charAt(0) }}
        </div>
        <div class="student-info">
          <h1 class="student-name">{{ studentInfo.name }}</h1>
          <p class="student-meta">
            <span>学号: {{ studentInfo.username }}</span>
            <span>课程: {{ courseName }}</span>
          </p>
        </div>
        <div class="header-stats">
          <div class="stat-item">
            <div class="stat-value">{{ reportData.student_total }}</div>
            <div class="stat-label">总评成绩</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ reportData.rank }}</div>
            <div class="stat-label">班级排名</div>
          </div>
          <div class="stat-item">
            <div class="stat-value">{{ reportData.total_students }}</div>
            <div class="stat-label">班级人数</div>
          </div>
        </div>
      </div>
    </div>
    
    <el-row :gutter="20">
      <!-- 成绩对比 -->
      <el-col :xs="24" :lg="12">
        <div class="card">
          <div class="card-header">
            <span class="title">各考核项与班级均分对比</span>
          </div>
          <div class="chart-container" ref="compareChartRef"></div>
        </div>
      </el-col>
      
      <!-- 学习画像雷达图 -->
      <el-col :xs="24" :lg="12">
        <div class="card">
          <div class="card-header">
            <span class="title">学习画像</span>
          </div>
          <div class="chart-container" ref="portraitChartRef"></div>
        </div>
      </el-col>
    </el-row>
    
    <!-- 成绩详情表 -->
    <div class="card">
      <div class="card-header">
        <span class="title">成绩详情</span>
      </div>
      <el-table :data="gradeDetails" stripe>
        <el-table-column prop="name" label="考核项目" />
        <el-table-column prop="weight" label="权重" width="80">
          <template #default="{ row }">
            {{ row.weight }}%
          </template>
        </el-table-column>
        <el-table-column prop="student_score" label="个人成绩" width="100">
          <template #default="{ row }">
            <span :class="getScoreClass(row.student_score, row.class_average)">
              {{ row.student_score }}
            </span>
          </template>
        </el-table-column>
        <el-table-column prop="class_average" label="班级均分" width="100" />
        <el-table-column label="差异" width="90">
          <template #default="{ row }">
            <span :class="row.difference >= 0 ? 'positive' : 'negative'">
              {{ row.difference >= 0 ? '+' : '' }}{{ row.difference }}
            </span>
          </template>
        </el-table-column>
        <el-table-column label="目标分" width="90" align="center">
          <template #default="{ row }">
            <span v-if="row.target_score != null">{{ row.target_score }}</span>
            <span v-else class="empty-text">未设置</span>
          </template>
        </el-table-column>
        <el-table-column label="距目标" width="100">
          <template #default="{ row }">
            <template v-if="row.gap_to_target != null">
              <span :class="row.gap_to_target >= 0 ? 'positive' : 'negative'">
                {{ row.gap_to_target >= 0 ? '+' : '' }}{{ row.gap_to_target }}
              </span>
            </template>
            <span v-else class="empty-text">-</span>
          </template>
        </el-table-column>
        <el-table-column label="评价" width="120">
          <template #default="{ row }">
            <el-tag :type="getEvaluationTag(row.difference)">
              {{ getEvaluation(row.difference) }}
            </el-tag>
          </template>
        </el-table-column>
      </el-table>
    </div>
    
    <!-- 教师评语 -->
    <div class="card evaluation-card">
      <div class="card-header">
        <span class="title">教师评语</span>
        <el-button type="primary" size="small" @click="openEvaluationDialog">
          <el-icon><EditPen /></el-icon>新增评语
        </el-button>
      </div>
      <div class="evaluation-list" v-if="evaluations.length">
        <div v-for="(eva, idx) in evaluations" :key="eva.id" class="evaluation-item" :class="{ latest: idx === 0 }">
          <div class="eva-head">
            <span class="eva-tag" v-if="idx === 0">最新</span>
            <span class="eva-time">{{ formatTime(eva.created_at) }}</span>
            <span class="eva-related" v-if="eva.related_warning_id">关联预警 #{{ eva.related_warning_id }}</span>
            <el-button type="danger" link size="small" @click="removeEvaluation(eva)">删除</el-button>
          </div>
          <div class="eva-content">{{ eva.content }}</div>
        </div>
      </div>
      <el-empty v-else description="暂无评语，点击右上角新增" :image-size="80" />
    </div>

    <!-- 学习建议 -->
    <div class="card suggestions-card">
      <div class="card-header">
        <span class="title">学习建议</span>
      </div>
      <div class="suggestions-content">
        <div v-for="(suggestion, index) in suggestions" :key="index" class="suggestion-item">
          <el-icon :color="suggestion.type === 'strength' ? '#67C23A' : '#E6A23C'">
            <component :is="suggestion.type === 'strength' ? 'CircleCheck' : 'Warning'" />
          </el-icon>
          <span>{{ suggestion.text }}</span>
        </div>
      </div>
    </div>

    <!-- 评语编辑对话框 -->
    <el-dialog v-model="evaluationDialogVisible" title="新增评语" width="520px">
      <el-form :model="evaluationForm" label-width="80px">
        <el-form-item label="评语">
          <el-input v-model="evaluationForm.content" type="textarea" :rows="5" maxlength="2000" show-word-limit placeholder="请输入对该学生的评语" />
        </el-form-item>
        <el-form-item>
          <el-checkbox v-model="evaluationForm.notify_student">同时发送消息通知给学生</el-checkbox>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="evaluationDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="evaluationSubmitting" @click="submitEvaluation">提交</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { ElMessage, ElMessageBox } from 'element-plus'
import { CircleCheck, Warning, ArrowLeft, EditPen } from '@element-plus/icons-vue'
import dayjs from 'dayjs'
import { getCourseDetail } from '@/api/course'
import { getStudentReport, getStudentPortrait } from '@/api/analysis'
import { createEvaluation, getCourseStudentEvaluations, deleteEvaluation } from '@/api/evaluation'

const route = useRoute()
const router = useRouter()
const courseId = route.params.courseId
const studentId = route.params.studentId

// 返回上一页
function goBack() {
  router.push(`/courses/${courseId}/students`)
}

const courseName = ref('')
const studentInfo = ref({})
const reportData = ref({})
const gradeDetails = ref([])
const portraitData = ref([])

const compareChartRef = ref(null)
const portraitChartRef = ref(null)
let compareChart = null
let portraitChart = null

// 评语相关
const evaluations = ref([])
const evaluationDialogVisible = ref(false)
const evaluationSubmitting = ref(false)
const evaluationForm = reactive({
  content: '',
  notify_student: true,
})

function formatTime(t) {
  return t ? dayjs(t).format('YYYY-MM-DD HH:mm') : '-'
}

async function loadEvaluations() {
  try {
    const res = await getCourseStudentEvaluations(courseId, studentId)
    if (res.code === 200) {
      evaluations.value = res.data.list || []
    }
  } catch (e) {
    console.error('加载评语失败', e)
  }
}

function openEvaluationDialog() {
  evaluationForm.content = ''
  evaluationForm.notify_student = true
  evaluationDialogVisible.value = true
}

async function submitEvaluation() {
  if (!evaluationForm.content?.trim()) {
    ElMessage.warning('请输入评语内容')
    return
  }
  evaluationSubmitting.value = true
  try {
    const res = await createEvaluation({
      course_id: parseInt(courseId),
      student_id: parseInt(studentId),
      content: evaluationForm.content.trim(),
      notify_student: evaluationForm.notify_student,
    })
    if (res.code === 200) {
      ElMessage.success('评语已发布')
      evaluationDialogVisible.value = false
      loadEvaluations()
    }
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '评语发布失败')
  } finally {
    evaluationSubmitting.value = false
  }
}

function removeEvaluation(eva) {
  ElMessageBox.confirm('确定删除该评语吗？此操作不可撤销。', '提示', {
    type: 'warning',
  }).then(async () => {
    try {
      await deleteEvaluation(eva.id)
      ElMessage.success('已删除')
      loadEvaluations()
    } catch (e) {
      ElMessage.error('删除失败')
    }
  })
}

const suggestions = computed(() => {
  const result = []
  gradeDetails.value.forEach(item => {
    if (item.difference >= 10) {
      result.push({
        type: 'strength',
        text: `${item.name}表现优秀，高于班级平均${item.difference}分，继续保持！`
      })
    } else if (item.difference <= -10) {
      result.push({
        type: 'weakness',
        text: `${item.name}需要加强，低于班级平均${Math.abs(item.difference)}分，建议多做练习。`
      })
    }
  })
  
  if (result.length === 0) {
    result.push({
      type: 'strength',
      text: '各项成绩表现均衡，继续保持良好学习状态！'
    })
  }
  
  return result
})

function getScoreClass(score, average) {
  if (score >= average) return 'score-high'
  return 'score-low'
}

function getEvaluation(diff) {
  if (diff >= 10) return '优秀'
  if (diff >= 0) return '良好'
  if (diff >= -10) return '一般'
  return '需加强'
}

function getEvaluationTag(diff) {
  if (diff >= 10) return 'success'
  if (diff >= 0) return ''
  if (diff >= -10) return 'warning'
  return 'danger'
}

async function loadData() {
  // 加载课程信息
  const courseRes = await getCourseDetail(courseId)
  if (courseRes.code === 200) {
    courseName.value = courseRes.data.name
  }
  
  // 加载学生报告
  const reportRes = await getStudentReport(studentId, courseId)
  if (reportRes.code === 200) {
    studentInfo.value = reportRes.data.student
    const courseReport = reportRes.data.courses[0]
    if (courseReport) {
      reportData.value = courseReport
      gradeDetails.value = courseReport.items
      
      // 绘制对比图
      drawCompareChart(courseReport.items)
    }
  }
  
  // 加载学习画像（传递课程ID以获取班级平均数据）
  const portraitRes = await getStudentPortrait(studentId, courseId)
  if (portraitRes.code === 200) {
    portraitData.value = portraitRes.data.dimensions
    drawPortraitChart(portraitRes.data.dimensions)
  }
}

function drawCompareChart(items) {
  compareChart = echarts.init(compareChartRef.value)
  compareChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' }
    },
    legend: {
      data: ['个人成绩', '班级均分']
    },
    xAxis: {
      type: 'category',
      data: items.map(item => item.name)
    },
    yAxis: {
      type: 'value',
      max: 100
    },
    series: [
      {
        name: '个人成绩',
        type: 'bar',
        data: items.map(item => item.student_score),
        itemStyle: { color: '#409EFF', borderRadius: [4, 4, 0, 0] }
      },
      {
        name: '班级均分',
        type: 'bar',
        data: items.map(item => item.class_average),
        itemStyle: { color: '#E6A23C', borderRadius: [4, 4, 0, 0] }
      }
    ]
  })
}

function drawPortraitChart(dimensions) {
  if (dimensions.length === 0) return
  
  portraitChart = echarts.init(portraitChartRef.value)
  portraitChart.setOption({
    tooltip: {
      trigger: 'item'
    },
    legend: {
      data: ['个人成绩', '班级平均'],
      bottom: 0
    },
    radar: {
      indicator: dimensions.map(d => ({
        name: d.dimension,
        max: 100
      }))
    },
    series: [{
      type: 'radar',
      data: [
        {
          value: dimensions.map(d => d.score),
          name: '个人成绩',
          areaStyle: {
            color: 'rgba(103, 194, 58, 0.3)'
          },
          lineStyle: { color: '#67C23A', width: 2 },
          itemStyle: { color: '#67C23A' }
        },
        {
          value: dimensions.map(d => d.class_average || 0),
          name: '班级平均',
          areaStyle: {
            color: 'rgba(230, 162, 60, 0.2)'
          },
          lineStyle: { color: '#E6A23C', width: 2, type: 'dashed' },
          itemStyle: { color: '#E6A23C' }
        }
      ]
    }]
  })
}

function handleResize() {
  compareChart?.resize()
  portraitChart?.resize()
}

onMounted(() => {
  loadData()
  loadEvaluations()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  compareChart?.dispose()
  portraitChart?.dispose()
})
</script>

<style lang="scss" scoped>
.student-analysis-container {
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
  overflow-x: hidden;
  
  .back-bar {
    margin-bottom: 16px;
  }
  
  .student-header-card {
    background: linear-gradient(135deg, #67C23A 0%, #85ce61 50%, #b3e19d 100%);
    border-radius: 16px;
    padding: 30px 40px;
    color: #fff;
    margin-bottom: 20px;
    
    .header-content {
      display: flex;
      align-items: center;
      gap: 24px;
    }
    
    .student-avatar {
      width: 80px;
      height: 80px;
      background: rgba(255, 255, 255, 0.2);
      border-radius: 50%;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 32px;
      font-weight: 700;
    }
    
    .student-info {
      flex: 1;
      
      .student-name {
        font-size: 28px;
        font-weight: 700;
        margin-bottom: 8px;
      }
      
      .student-meta {
        font-size: 14px;
        opacity: 0.9;
        
        span {
          margin-right: 20px;
        }
      }
    }
    
    .header-stats {
      display: flex;
      gap: 40px;
      
      .stat-item {
        text-align: center;
        
        .stat-value {
          font-size: 28px;
          font-weight: 700;
        }
        
        .stat-label {
          font-size: 12px;
          opacity: 0.9;
        }
      }
    }
  }
  
  .chart-container {
    height: 300px;
  }
  
  .score-high {
    color: #67C23A;
    font-weight: 600;
  }
  
  .score-low {
    color: #F56C6C;
    font-weight: 600;
  }
  
  .positive {
    color: #67C23A;
    font-weight: 500;
  }
  
  .negative {
    color: #F56C6C;
    font-weight: 500;
  }

  .empty-text {
    color: #c0c4cc;
    font-size: 12px;
  }
  
  .suggestions-card {
    .suggestions-content {
      .suggestion-item {
        display: flex;
        align-items: center;
        gap: 12px;
        padding: 12px 0;
        border-bottom: 1px solid #f0f2f5;
        font-size: 14px;
        color: #606266;
        
        &:last-child {
          border-bottom: none;
        }
      }
    }
  }

  .evaluation-card {
    .evaluation-list {
      .evaluation-item {
        padding: 12px 16px;
        border: 1px solid #ebeef5;
        border-radius: 8px;
        margin-bottom: 10px;
        background: #fafbfc;

        &.latest {
          border-color: #c6e2ff;
          background: #f0f9ff;
        }

        .eva-head {
          display: flex;
          align-items: center;
          gap: 12px;
          font-size: 12px;
          color: #909399;
          margin-bottom: 6px;

          .eva-tag {
            background: #409EFF;
            color: #fff;
            padding: 1px 6px;
            border-radius: 4px;
            font-size: 11px;
          }

          .eva-related {
            color: #E6A23C;
          }
        }

        .eva-content {
          color: #303133;
          line-height: 1.6;
          white-space: pre-wrap;
          font-size: 14px;
        }
      }
    }
  }
}
</style>
