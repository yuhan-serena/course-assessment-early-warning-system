<template>
  <div class="my-report-container">
    <div class="page-header">
      <div class="header-main">
        <h1 class="page-title">学情报告</h1>
        <p class="page-desc">您的个人学习分析与画像</p>
      </div>
      <div class="header-filter">
        <span class="filter-label">查看维度：</span>
        <el-select v-model="selectedCourseId" placeholder="选择课程" style="width: 220px" @change="onCourseChange">
          <el-option label="全部课程综合" :value="0" />
          <el-option
            v-for="course in courseOptions"
            :key="course.id"
            :label="course.name"
            :value="course.id"
          />
        </el-select>
      </div>
    </div>
    
    <!-- 学习概况 -->
    <el-row :gutter="20" class="overview-row">
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card" style="background: linear-gradient(135deg, #409EFF 0%, #66b1ff 100%)">
          <div class="stat-content">
            <div class="stat-value">{{ overview.courseCount }}</div>
            <div class="stat-label">选修课程</div>
          </div>
          <div class="stat-icon">
            <el-icon :size="40"><Reading /></el-icon>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card" style="background: linear-gradient(135deg, #67C23A 0%, #85ce61 100%)">
          <div class="stat-content">
            <div class="stat-value">{{ overview.averageScore }}</div>
            <div class="stat-label">平均成绩</div>
          </div>
          <div class="stat-icon">
            <el-icon :size="40"><TrendCharts /></el-icon>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card" style="background: linear-gradient(135deg, #E6A23C 0%, #ebb563 100%)">
          <div class="stat-content">
            <div class="stat-value">{{ overview.engagement }}%</div>
            <div class="stat-label">学习投入度</div>
          </div>
          <div class="stat-icon">
            <el-icon :size="40"><Timer /></el-icon>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card" style="background: linear-gradient(135deg, #909399 0%, #a6a9ad 100%)">
          <div class="stat-content">
            <div class="stat-value">{{ overview.engagementLevel }}</div>
            <div class="stat-label">投入度等级</div>
          </div>
          <div class="stat-icon">
            <el-icon :size="40"><Medal /></el-icon>
          </div>
        </div>
      </el-col>
    </el-row>
    
    <el-row :gutter="20">
      <!-- 学习画像雷达图 -->
      <el-col :xs="24" :lg="12">
        <div class="card">
          <div class="card-header">
            <span class="title">学习画像</span>
          </div>
          <div class="chart-container" ref="portraitChartRef"></div>
        </div>
      </el-col>
      
      <!-- 与均分对比 -->
      <el-col :xs="24" :lg="12">
        <div class="card">
          <div class="card-header">
            <span class="title">成绩与班级均分对比</span>
          </div>
          <div class="chart-container" ref="compareChartRef"></div>
        </div>
      </el-col>
    </el-row>
    
    <!-- 各课程详情 -->
    <div class="card">
      <div class="card-header">
        <span class="title">各课程学情详情</span>
      </div>
      
      <el-collapse v-model="activeCollapse">
        <el-collapse-item
          v-for="course in courseReports"
          :key="course.course_id"
          :title="course.course_name"
          :name="course.course_id"
        >
          <div class="course-detail">
            <div class="course-stats">
              <div class="stat">
                <span class="label">总评成绩</span>
                <span class="value">{{ course.student_total }}</span>
              </div>
              <div class="stat">
                <span class="label">班级平均</span>
                <span class="value">{{ course.class_average }}</span>
              </div>
              <div class="stat">
                <span class="label">排名</span>
                <span class="value">{{ course.rank }} / {{ course.total_students }}</span>
              </div>
            </div>
            
            <el-table :data="course.items" stripe size="small">
              <el-table-column prop="name" label="考核项" />
              <el-table-column prop="student_score" label="个人成绩" width="100">
                <template #default="{ row }">
                  <span :class="row.difference >= 0 ? 'positive' : 'negative'">
                    {{ row.student_score }}
                  </span>
                </template>
              </el-table-column>
              <el-table-column prop="class_average" label="班级均分" width="100" />
              <el-table-column label="差异" width="80">
                <template #default="{ row }">
                  <span :class="row.difference >= 0 ? 'positive' : 'negative'">
                    {{ row.difference >= 0 ? '+' : '' }}{{ row.difference }}
                  </span>
                </template>
              </el-table-column>
            </el-table>

            <!-- 老师评语 -->
            <div class="teacher-evaluation" v-if="evaluationMap[course.course_id]">
              <div class="eva-header">
                <el-icon color="#409EFF"><ChatLineSquare /></el-icon>
                <span class="eva-title">老师评语</span>
                <span class="eva-time">{{ formatTime(evaluationMap[course.course_id].created_at) }}</span>
              </div>
              <div class="eva-content">{{ evaluationMap[course.course_id].content }}</div>
            </div>
          </div>
        </el-collapse-item>
      </el-collapse>
    </div>
    
    <!-- 学习建议 -->
    <div class="card suggestions">
      <div class="card-header">
        <span class="title">个性化学习建议</span>
      </div>
      <div class="suggestions-list">
        <div v-for="(suggestion, index) in suggestions" :key="index" class="suggestion-item">
          <div class="suggestion-icon" :class="suggestion.type">
            <el-icon v-if="suggestion.type === 'strength'"><CircleCheck /></el-icon>
            <el-icon v-else-if="suggestion.type === 'weakness'"><Warning /></el-icon>
            <el-icon v-else><InfoFilled /></el-icon>
          </div>
          <div class="suggestion-content">
            <h4>{{ suggestion.title }}</h4>
            <p>{{ suggestion.content }}</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted, computed } from 'vue'
import { Reading, TrendCharts, Timer, Medal, CircleCheck, Warning, InfoFilled, ChatLineSquare } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import dayjs from 'dayjs'
import { useUserStore } from '@/stores/user'
import { getStudentReport, getStudentPortrait } from '@/api/analysis'
import { getStudentEvaluations } from '@/api/evaluation'

const userStore = useUserStore()

const portraitChartRef = ref(null)
const compareChartRef = ref(null)
let portraitChart = null
let compareChart = null

const courseReports = ref([])
const portraitData = ref([])
const activeCollapse = ref([])

// 课程选择：0 表示全部综合
const selectedCourseId = ref(0)
const courseOptions = ref([])

// 评语：按 course_id 索引，每门课最新一条
const evaluationMap = ref({})

function formatTime(t) {
  return t ? dayjs(t).format('YYYY-MM-DD HH:mm') : ''
}

async function loadEvaluations() {
  try {
    const res = await getStudentEvaluations(userStore.user.id)
    if (res.code === 200) {
      const map = {}
      ;(res.data.list || []).forEach(it => {
        map[it.course_id] = it
      })
      evaluationMap.value = map
    }
  } catch (e) {
    console.error('加载评语失败', e)
  }
}

const overview = reactive({
  courseCount: 0,
  averageScore: 0,
  engagement: 0,
  engagementLevel: '-'
})

const suggestions = computed(() => {
  const result = []
  
  // 教师评语优先置顶（最多 2 条最新）
  const evas = Object.values(evaluationMap.value)
  evas
    .slice()
    .sort((a, b) => new Date(b.created_at) - new Date(a.created_at))
    .slice(0, 2)
    .forEach(eva => {
      result.push({
        type: 'info',
        title: `老师对你在《${eva.course_name || ''}》的评语`,
        content: eva.content,
      })
    })
  
  // 基于课程报告生成建议
  courseReports.value.forEach(course => {
    course.items.forEach(item => {
      if (item.difference >= 15) {
        result.push({
          type: 'strength',
          title: `${course.course_name} - ${item.name}`,
          content: `您在该项表现优异，高于班级平均${item.difference}分，继续保持！`
        })
      } else if (item.difference <= -15) {
        result.push({
          type: 'weakness',
          title: `${course.course_name} - ${item.name}`,
          content: `该项低于班级平均${Math.abs(item.difference)}分，建议加强练习，多向老师请教。`
        })
      }
    })
  })
  
  if (result.length === 0) {
    result.push({
      type: 'info',
      title: '学习状态良好',
      content: '您各科成绩表现均衡，继续保持稳定的学习节奏！'
    })
  }
  
  return result.slice(0, 5)
})

async function loadReport() {
  const courseId = selectedCourseId.value > 0 ? selectedCourseId.value : null
  const res = await getStudentReport(userStore.user.id, courseId)
  if (res.code === 200) {
    courseReports.value = res.data.courses
    
    // 全部综合时 courseOptions 由本次结果回填一次；选课模式不覆盖完整列表
    if (!courseId && courseOptions.value.length === 0) {
      courseOptions.value = res.data.courses.map(c => ({ id: c.course_id, name: c.course_name }))
    }
    
    overview.courseCount = courseReports.value.length
    
    // 计算平均分
    if (courseReports.value.length > 0) {
      const total = courseReports.value.reduce((sum, c) => sum + c.student_total, 0)
      overview.averageScore = (total / courseReports.value.length).toFixed(1)
      
      activeCollapse.value = courseReports.value.map(c => c.course_id)
      
      // 绘制对比图
      drawCompareChart()
    }
  }
}

async function loadPortrait() {
  const courseId = selectedCourseId.value > 0 ? selectedCourseId.value : null
  const res = await getStudentPortrait(userStore.user.id, courseId)
  if (res.code === 200) {
    portraitData.value = res.data.dimensions
    overview.engagement = res.data.engagement?.score || 0
    overview.engagementLevel = res.data.engagement?.level || '-'
    
    drawPortraitChart()
  }
}

async function onCourseChange() {
  // 销毁已有图表，避免脏渲染
  portraitChart?.dispose()
  compareChart?.dispose()
  portraitChart = null
  compareChart = null
  await loadReport()
  await loadPortrait()
}

function drawPortraitChart() {
  if (!portraitData.value.length) return
  
  portraitChart = echarts.init(portraitChartRef.value)
  portraitChart.setOption({
    tooltip: {},
    radar: {
      indicator: portraitData.value.map(d => ({
        name: d.dimension,
        max: 100
      }))
    },
    series: [{
      type: 'radar',
      data: [{
        value: portraitData.value.map(d => d.score),
        name: '学习画像',
        areaStyle: {
          color: 'rgba(64, 158, 255, 0.3)'
        },
        lineStyle: { color: '#409EFF', width: 2 },
        itemStyle: { color: '#409EFF' }
      }]
    }]
  })
}

function drawCompareChart() {
  if (!courseReports.value.length) return
  
  // 收集所有课程的对比数据
  const allItems = []
  courseReports.value.forEach(course => {
    course.items.forEach(item => {
      allItems.push({
        name: `${course.course_name}\n${item.name}`,
        student: item.student_score,
        classAvg: item.class_average
      })
    })
  })
  
  // 只取前8个
  const displayItems = allItems.slice(0, 8)
  
  compareChart = echarts.init(compareChartRef.value)
  compareChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' }
    },
    legend: {
      data: ['个人成绩', '班级均分']
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '15%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: displayItems.map(i => i.name),
      axisLabel: {
        rotate: 30,
        fontSize: 10
      }
    },
    yAxis: {
      type: 'value',
      max: 100
    },
    series: [
      {
        name: '个人成绩',
        type: 'line',
        data: displayItems.map(i => i.student),
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        lineStyle: { color: '#409EFF', width: 3 },
        itemStyle: { color: '#409EFF' }
      },
      {
        name: '班级均分',
        type: 'line',
        data: displayItems.map(i => i.classAvg),
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        lineStyle: { color: '#E6A23C', width: 3 },
        itemStyle: { color: '#E6A23C' }
      }
    ]
  })
}

function handleResize() {
  portraitChart?.resize()
  compareChart?.resize()
}

onMounted(() => {
  loadReport()
  loadPortrait()
  loadEvaluations()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  portraitChart?.dispose()
  compareChart?.dispose()
})
</script>

<style lang="scss" scoped>
.my-report-container {
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
  overflow-x: hidden;
  
  .page-header {
    margin-bottom: 24px;
    display: flex;
    justify-content: space-between;
    align-items: flex-end;
    flex-wrap: wrap;
    gap: 12px;
    
    .page-title {
      font-size: 24px;
      font-weight: 600;
      color: #303133;
      margin-bottom: 8px;
    }
    
    .page-desc {
      color: #909399;
      font-size: 14px;
    }

    .header-filter {
      display: flex;
      align-items: center;
      gap: 8px;
      .filter-label {
        font-size: 13px;
        color: #606266;
      }
    }
  }
  
  .overview-row {
    margin-bottom: 20px;
    
    .stat-card {
      border-radius: 12px;
      padding: 24px;
      color: #fff;
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 20px;
      
      .stat-content {
        .stat-value {
          font-size: 28px;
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
  
  .chart-container {
    height: 300px;
  }
  
  .course-detail {
    .course-stats {
      display: flex;
      gap: 40px;
      margin-bottom: 16px;
      
      .stat {
        .label {
          display: block;
          font-size: 12px;
          color: #909399;
          margin-bottom: 4px;
        }
        
        .value {
          font-size: 20px;
          font-weight: 600;
          color: #409EFF;
        }
      }
    }

    .teacher-evaluation {
      margin-top: 16px;
      padding: 12px 16px;
      background: #f0f9ff;
      border-left: 3px solid #409EFF;
      border-radius: 4px;

      .eva-header {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 6px;
        font-size: 13px;

        .eva-title {
          color: #409EFF;
          font-weight: 600;
        }
        .eva-time {
          color: #909399;
          font-size: 12px;
          margin-left: auto;
        }
      }
      .eva-content {
        font-size: 14px;
        color: #303133;
        line-height: 1.6;
        white-space: pre-wrap;
      }
    }
  }
  
  .positive {
    color: #67C23A;
  }
  
  .negative {
    color: #F56C6C;
  }
  
  .suggestions {
    .suggestions-list {
      .suggestion-item {
        display: flex;
        gap: 16px;
        padding: 16px 0;
        border-bottom: 1px solid #f0f2f5;
        
        &:last-child {
          border-bottom: none;
        }
        
        .suggestion-icon {
          width: 40px;
          height: 40px;
          border-radius: 10px;
          display: flex;
          align-items: center;
          justify-content: center;
          flex-shrink: 0;
          
          &.strength {
            background: #f0f9eb;
            color: #67C23A;
          }
          
          &.weakness {
            background: #fdf6ec;
            color: #E6A23C;
          }
          
          &.info {
            background: #f4f4f5;
            color: #909399;
          }
        }
        
        .suggestion-content {
          h4 {
            font-size: 14px;
            font-weight: 600;
            color: #303133;
            margin-bottom: 4px;
          }
          
          p {
            font-size: 13px;
            color: #606266;
            line-height: 1.5;
          }
        }
      }
    }
  }
}
</style>
