<template>
  <div class="my-grades-container">
    <div class="page-header">
      <h1 class="page-title">我的成绩</h1>
      <div class="header-actions">
        <el-radio-group v-model="displayMode" size="small">
          <el-radio-button label="score">百分制</el-radio-button>
          <el-radio-button label="grade">等级制</el-radio-button>
        </el-radio-group>
      </div>
    </div>
    
    <!-- 课程选择 -->
    <div class="course-tabs">
      <el-tabs v-model="activeCourse" @tab-change="loadGrades">
        <el-tab-pane
          v-for="course in courses"
          :key="course.id"
          :label="course.name"
          :name="String(course.id)"
        />
      </el-tabs>
    </div>
    
    <!-- 成绩概览 -->
    <div class="grade-overview" v-if="gradeData">
      <div class="overview-card total">
        <div class="card-content">
          <span class="label">总评成绩</span>
          <span class="value" v-if="displayMode === 'score'">{{ gradeData.total_score }}</span>
          <span class="value grade" v-else>{{ gradeData.grade_level }}</span>
        </div>
        <div class="card-icon">
          <el-icon :size="32"><Trophy /></el-icon>
        </div>
      </div>
      
      <div class="overview-card rank" v-if="gradeData.rank">
        <div class="card-content">
          <span class="label">班级排名</span>
          <span class="value">第 {{ gradeData.rank }} 名</span>
        </div>
        <div class="card-icon">
          <el-icon :size="32"><Medal /></el-icon>
        </div>
      </div>
    </div>
    
    <!-- 各项成绩 -->
    <div class="card">
      <div class="card-header">
        <span class="title">各考核项成绩</span>
      </div>
      
      <el-table :data="gradeData?.grades || []" stripe v-loading="loading">
        <el-table-column prop="item_name" label="考核项目" min-width="150" />
        <el-table-column prop="weight" label="权重" width="100">
          <template #default="{ row }">
            {{ row.weight }}%
          </template>
        </el-table-column>
        <el-table-column label="成绩" width="120">
          <template #default="{ row }">
            <span v-if="displayMode === 'score'" :class="getScoreClass(row.score, row.max_score)">
              {{ row.score ?? '-' }}
            </span>
            <el-tag v-else :type="getGradeTagType(row.score, row.max_score)">
              {{ scoreToGrade(row.score, row.max_score) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="max_score" label="满分" width="80" />
        <el-table-column label="加权得分" width="120">
          <template #default="{ row }">
            {{ row.weighted_score ?? '-' }}
          </template>
        </el-table-column>
      </el-table>
    </div>
    
    <!-- 成绩图表 -->
    <div class="card">
      <div class="card-header">
        <span class="title">各考核项得分率</span>
        <span class="chart-subtitle">柱体高度为得分率，便于跨满分横向对比；柱顶标注「原始分/满分（得分率%）」</span>
      </div>
      <div class="chart-container" ref="gradeChartRef"></div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted, watch } from 'vue'
import { Trophy, Medal } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import { useUserStore } from '@/stores/user'
import { getCourses } from '@/api/course'
import { getStudentCourseGrades } from '@/api/grade'
import { scoreToGrade, getGradeTagType, scoreToPercent } from '@/utils/grade'

const userStore = useUserStore()

const courses = ref([])
const activeCourse = ref('')
const gradeData = ref(null)
const loading = ref(false)
const displayMode = ref('score')
const gradeChartRef = ref(null)
let gradeChart = null

function getScoreClass(score, maxScore) {
  const pct = scoreToPercent(score, maxScore)
  if (pct === null) return ''
  if (pct >= 90) return 'score-excellent'
  if (pct >= 80) return 'score-good'
  if (pct >= 60) return 'score-pass'
  return 'score-fail'
}

async function loadCourses() {
  const res = await getCourses({})
  if (res.code === 200) {
    courses.value = res.data.list
    if (courses.value.length > 0) {
      activeCourse.value = String(courses.value[0].id)
      loadGrades()
    }
  }
}

async function loadGrades() {
  if (!activeCourse.value) return
  
  loading.value = true
  try {
    const res = await getStudentCourseGrades(userStore.user.id, activeCourse.value)
    if (res.code === 200) {
      gradeData.value = res.data
      drawChart()
    }
  } finally {
    loading.value = false
  }
}

function drawChart() {
  if (!gradeData.value?.grades?.length) return
  
  gradeChart = echarts.init(gradeChartRef.value)
  
  const items = gradeData.value.grades
  gradeChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' },
      formatter(params) {
        const p = params[0]
        const idx = p.dataIndex
        const i = items[idx]
        const pct = scoreToPercent(i.score, i.max_score)
        const pctStr = pct != null ? `${pct.toFixed(1)}%` : '-'
        return `${i.item_name}<br/>原始分：${i.score ?? '-'} / ${i.max_score ?? '-'}<br/>得分率：${pctStr}`
      }
    },
    grid: {
      left: '3%',
      right: '4%',
      bottom: '3%',
      containLabel: true
    },
    xAxis: {
      type: 'category',
      data: items.map(i => i.item_name)
    },
    yAxis: {
      type: 'value',
      max: 100
    },
    series: [{
      name: '得分率',
      type: 'bar',
      data: items.map(i => {
        const pct = scoreToPercent(i.score, i.max_score) ?? 0
        const rawLabel = i.score == null ? '-' : i.score
        const maxLabel = i.max_score ?? '-'
        return {
          value: pct,
          rawScore: i.score,
          maxScore: i.max_score,
          itemStyle: {
            color: pct >= 90 ? '#67C23A' : pct >= 60 ? '#409EFF' : '#F56C6C',
            borderRadius: [8, 8, 0, 0]
          },
          label: {
            show: true,
            position: 'top',
            formatter: () => `${rawLabel}/${maxLabel} (${pct.toFixed(1)}%)`,
            fontSize: 11,
            color: '#606266'
          }
        }
      })
    }]
  })
}

function handleResize() {
  gradeChart?.resize()
}

watch(displayMode, () => {
  // 切换显示模式
})

onMounted(() => {
  loadCourses()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  gradeChart?.dispose()
})
</script>

<style lang="scss" scoped>
.my-grades-container {
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
  overflow-x: hidden;
  
  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
    
    .page-title {
      font-size: 24px;
      font-weight: 600;
      color: #303133;
    }
  }
  
  .course-tabs {
    background: #fff;
    border-radius: 8px;
    padding: 0 20px;
    margin-bottom: 20px;
  }
  
  .grade-overview {
    display: flex;
    gap: 20px;
    margin-bottom: 20px;
    
    .overview-card {
      flex: 1;
      padding: 24px;
      border-radius: 12px;
      color: #fff;
      display: flex;
      justify-content: space-between;
      align-items: center;
      
      &.total {
        background: linear-gradient(135deg, #409EFF 0%, #66b1ff 100%);
      }
      
      &.rank {
        background: linear-gradient(135deg, #E6A23C 0%, #ebb563 100%);
      }
      
      .card-content {
        .label {
          display: block;
          font-size: 14px;
          opacity: 0.9;
          margin-bottom: 8px;
        }
        
        .value {
          font-size: 32px;
          font-weight: 700;
          
          &.grade {
            font-size: 40px;
          }
        }
      }
      
      .card-icon {
        opacity: 0.5;
      }
    }
  }
  
  .score-excellent {
    color: #67C23A;
    font-weight: 600;
  }
  
  .score-good {
    color: #409EFF;
    font-weight: 600;
  }
  
  .score-pass {
    color: #E6A23C;
    font-weight: 600;
  }
  
  .score-fail {
    color: #F56C6C;
    font-weight: 600;
  }
  
  .chart-container {
    height: 300px;
  }

  .chart-subtitle {
    font-size: 12px;
    color: #909399;
    margin-left: 12px;
  }
}
</style>
