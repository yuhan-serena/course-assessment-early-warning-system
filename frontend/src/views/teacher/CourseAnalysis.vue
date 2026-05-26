<template>
  <div class="course-analysis-container">
    <!-- 课程信息头 -->
    <div class="course-header-card">
      <div class="header-content">
        <div class="course-info">
          <h1 class="course-name">{{ courseName }} - 学情分析</h1>
          <p class="course-meta">
            <span>{{ studentCount }} 名学生</span>
            <span>{{ assessmentCount }} 个考核项</span>
          </p>
        </div>
        <div class="header-actions">
          <el-button @click="refreshData">
            <el-icon><Refresh /></el-icon>刷新数据
          </el-button>
        </div>
      </div>
    </div>
    
    <!-- 统计概览 -->
    <el-row :gutter="20" class="stat-row">
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card" style="background: linear-gradient(135deg, #409EFF 0%, #66b1ff 100%)">
          <div class="stat-content">
            <div class="stat-value">{{ stats.average }}</div>
            <div class="stat-label">平均分</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card" style="background: linear-gradient(135deg, #67C23A 0%, #85ce61 100%)">
          <div class="stat-content">
            <div class="stat-value">{{ stats.pass_rate }}%</div>
            <div class="stat-label">及格率</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card" style="background: linear-gradient(135deg, #E6A23C 0%, #ebb563 100%)">
          <div class="stat-content">
            <div class="stat-value">{{ stats.max }}</div>
            <div class="stat-label">最高分</div>
          </div>
        </div>
      </el-col>
      <el-col :xs="24" :sm="12" :md="6">
        <div class="stat-card" style="background: linear-gradient(135deg, #F56C6C 0%, #f78989 100%)">
          <div class="stat-content">
            <div class="stat-value">{{ stats.min }}</div>
            <div class="stat-label">最低分</div>
          </div>
        </div>
      </el-col>
    </el-row>
    
    <!-- 图表区域 -->
    <el-row :gutter="20">
      <!-- 成绩分布 -->
      <el-col :xs="24" :lg="12">
        <div class="card">
          <div class="card-header">
            <span class="title">成绩分布</span>
          </div>
          <div class="chart-container" ref="distributionChartRef"></div>
        </div>
      </el-col>
      
      <!-- 考核项雷达图 -->
      <el-col :xs="24" :lg="12">
        <div class="card">
          <div class="card-header">
            <span class="title">各考核项得分率</span>
          </div>
          <div class="chart-container" ref="radarChartRef"></div>
        </div>
      </el-col>
    </el-row>
    
    <!-- 目标达成度 -->
    <el-row :gutter="20">
      <el-col :xs="24" :lg="12">
        <div class="card">
          <div class="card-header">
            <span class="title">目标达成度分析</span>
            <el-tag v-if="achievementData.length" :type="overallAchievement >= 100 ? 'success' : 'warning'">
              整体达成度: {{ overallAchievement }}%
            </el-tag>
          </div>
          <template v-if="achievementData.length">
            <el-table :data="achievementData" stripe size="small">
              <el-table-column prop="item_name" label="考核项目" />
              <el-table-column prop="target_score" label="目标分" width="80" align="center" />
              <el-table-column prop="actual_average" label="实际均分" width="90" align="center" />
              <el-table-column label="达成度" width="160">
                <template #default="{ row }">
                  <el-progress
                    :percentage="Math.min(row.achievement_rate, 100)"
                    :color="row.achievement_rate >= 100 ? '#67C23A' : '#E6A23C'"
                    :stroke-width="12"
                  />
                </template>
              </el-table-column>
              <el-table-column prop="status" label="状态" width="80" align="center">
                <template #default="{ row }">
                  <el-tag size="small" :type="row.status === '达成' ? 'success' : 'warning'">
                    {{ row.status }}
                  </el-tag>
                </template>
              </el-table-column>
            </el-table>
          </template>
          <el-empty v-else description="该课程未设置考核项目标分">
            <el-button type="primary" @click="$router.push(`/courses/${courseId}`)">
              前往设置目标分
            </el-button>
          </el-empty>
        </div>
      </el-col>
      
      <!-- 目标达成度对比图 -->
      <el-col :xs="24" :lg="12" v-if="achievementData.length">
        <div class="card">
          <div class="card-header">
            <span class="title">目标 vs 实际对比</span>
          </div>
          <div class="chart-container" ref="achievementChartRef"></div>
        </div>
      </el-col>
    </el-row>
    
    <!-- 成绩趋势预测 -->
    <div class="card" v-if="predictionsData.predictions?.length">
      <div class="card-header">
        <span class="title">成绩趋势预测</span>
        <div class="risk-stats">
          <el-tag type="danger" effect="dark" round>高风险: {{ predictionsData.high_risk_count }} 人</el-tag>
          <el-tag type="warning" effect="dark" round>中风险: {{ predictionsData.medium_risk_count }} 人</el-tag>
        </div>
      </div>
      <el-alert
        title="基于学生已有过程性考核成绩，系统预测其期末总评成绩可能区间，并对潜在不及格学生进行早期预警。"
        type="info"
        show-icon
        :closable="false"
        style="margin-bottom: 16px"
      />
      <el-table :data="predictionsData.predictions" stripe max-height="300">
        <el-table-column prop="student_name" label="姓名" width="100" />
        <el-table-column prop="current_score" label="当前得分" width="100" align="center">
          <template #default="{ row }">
            <span>{{ row.current_score }}分</span>
          </template>
        </el-table-column>
        <el-table-column prop="predicted_score" label="预测总评" width="100" align="center">
          <template #default="{ row }">
            <span :class="row.predicted_score < 60 ? 'text-danger' : ''" style="font-weight: 600">
              {{ row.predicted_score }}分
            </span>
          </template>
        </el-table-column>
        <el-table-column label="预测区间" width="120" align="center">
          <template #default="{ row }">
            <span class="range-text">{{ row.predicted_range[0] }} ~ {{ row.predicted_range[1] }}</span>
          </template>
        </el-table-column>
        <el-table-column label="风险等级" width="100" align="center">
          <template #default="{ row }">
            <el-tag :type="getRiskTagType(row.risk_level)" effect="dark" size="small">
              {{ getRiskLabel(row.risk_level) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100" align="center">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="viewStudentAnalysis(row)">详情</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
    
    <!-- 成绩排名 -->
    <div class="card">
      <div class="card-header">
        <span class="title">成绩排名</span>
      </div>
      <el-table :data="rankingData" stripe max-height="400">
        <el-table-column prop="rank" label="排名" width="80">
          <template #default="{ row }">
            <span :class="['rank-badge', `rank-${row.rank}`]">{{ row.rank }}</span>
          </template>
        </el-table-column>
        <el-table-column prop="student_username" label="学号" width="140" />
        <el-table-column prop="student_name" label="姓名" width="100" />
        <el-table-column prop="total_score" label="总评成绩" width="120">
          <template #default="{ row }">
            <span class="score">{{ row.total_score }}</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button type="primary" link @click="viewStudentAnalysis(row)">
              详细分析
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { Refresh } from '@element-plus/icons-vue'
import * as echarts from 'echarts'
import { getCourseDetail } from '@/api/course'
import { getCourseAssessments } from '@/api/assessment'
import { getGradeDistribution, getRadarData, getRankingData, getAchievementData, getPredictions } from '@/api/analysis'

const route = useRoute()
const router = useRouter()
const courseId = route.params.id

const courseName = ref('')
const studentCount = ref(0)
const assessmentCount = ref(0)

const stats = ref({
  average: 0,
  pass_rate: 0,
  max: 0,
  min: 0
})

const rankingData = ref([])
const achievementData = ref([])
const overallAchievement = ref(0)
const predictionsData = ref({ predictions: [], high_risk_count: 0, medium_risk_count: 0 })

const distributionChartRef = ref(null)
const radarChartRef = ref(null)
const achievementChartRef = ref(null)
let distributionChart = null
let radarChart = null
let achievementChart = null

async function loadCourseInfo() {
  const res = await getCourseDetail(courseId)
  if (res.code === 200) {
    courseName.value = res.data.name
    studentCount.value = res.data.student_count || 0
  }
  
  const assessRes = await getCourseAssessments(courseId)
  if (assessRes.code === 200) {
    assessmentCount.value = assessRes.data.list.length
  }
}

async function loadDistribution() {
  const res = await getGradeDistribution(courseId)
  if (res.code === 200) {
    stats.value = res.data.stats
    
    // 使用10分一段的详细分布数据绘制折线图
    const distribution = res.data.distribution_detail || res.data.distribution
    distributionChart = echarts.init(distributionChartRef.value)
    distributionChart.setOption({
      tooltip: { 
        trigger: 'axis',
        formatter: '{b}<br/>人数: {c}人'
      },
      grid: {
        left: '3%',
        right: '4%',
        bottom: '3%',
        containLabel: true
      },
      xAxis: {
        type: 'category',
        data: Object.keys(distribution),
        boundaryGap: false,
        axisLabel: {
          interval: 0,
          rotate: 30
        }
      },
      yAxis: {
        type: 'value',
        name: '人数(个)',
        minInterval: 1
      },
      series: [{
        name: '人数',
        type: 'line',
        data: Object.values(distribution),
        smooth: true,
        symbol: 'circle',
        symbolSize: 8,
        lineStyle: {
          color: '#409EFF',
          width: 3
        },
        itemStyle: {
          color: '#409EFF'
        },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(64, 158, 255, 0.5)' },
              { offset: 1, color: 'rgba(64, 158, 255, 0.1)' }
            ]
          }
        }
      }]
    })
  }
}

async function loadRadar() {
  const res = await getRadarData(courseId)
  if (res.code === 200) {
    const items = res.data.items
    
    radarChart = echarts.init(radarChartRef.value)
    radarChart.setOption({
      tooltip: {},
      radar: {
        indicator: items.map(item => ({
          name: item.name,
          max: 100
        }))
      },
      series: [{
        type: 'radar',
        data: [{
          value: items.map(item => item.score_rate),
          name: '得分率',
          areaStyle: {
            color: 'rgba(64, 158, 255, 0.3)'
          },
          lineStyle: {
            color: '#409EFF'
          },
          itemStyle: {
            color: '#409EFF'
          }
        }]
      }]
    })
  }
}

async function loadRanking() {
  const res = await getRankingData(courseId)
  if (res.code === 200) {
    rankingData.value = res.data.ranking
  }
}

async function loadAchievement() {
  const res = await getAchievementData(courseId)
  if (res.code === 200) {
    achievementData.value = res.data.items
    overallAchievement.value = res.data.overall_achievement_rate
    // 绘制达成度对比图
    if (achievementData.value.length) {
      setTimeout(() => drawAchievementChart(), 100)
    }
  }
}

async function loadPredictions() {
  try {
    const res = await getPredictions(courseId)
    if (res.code === 200) {
      predictionsData.value = res.data
    }
  } catch (e) {
    console.error('加载预测数据失败', e)
  }
}

function drawAchievementChart() {
  if (!achievementChartRef.value || !achievementData.value.length) return
  
  if (achievementChart) achievementChart.dispose()
  achievementChart = echarts.init(achievementChartRef.value)
  
  const items = achievementData.value
  achievementChart.setOption({
    tooltip: {
      trigger: 'axis',
      axisPointer: { type: 'shadow' }
    },
    legend: {
      data: ['目标分数', '实际均分'],
      top: 10
    },
    grid: {
      left: '3%', right: '4%', bottom: '3%', containLabel: true
    },
    xAxis: {
      type: 'category',
      data: items.map(i => i.item_name),
      axisLabel: {
        interval: 0,
        rotate: items.length > 4 ? 15 : 0
      }
    },
    yAxis: { type: 'value', max: 100 },
    series: [
      {
        name: '目标分数',
        type: 'bar',
        barWidth: '30%',
        data: items.map(i => i.target_score),
        itemStyle: { color: '#E6A23C', borderRadius: [4, 4, 0, 0] }
      },
      {
        name: '实际均分',
        type: 'bar',
        barWidth: '30%',
        data: items.map(i => i.actual_average),
        itemStyle: {
          color: (params) => {
            return items[params.dataIndex].status === '达成' ? '#67C23A' : '#F56C6C'
          },
          borderRadius: [4, 4, 0, 0]
        }
      }
    ]
  })
}

function getRiskTagType(level) {
  const map = { high: 'danger', medium: 'warning', low: 'success' }
  return map[level] || 'info'
}

function getRiskLabel(level) {
  const map = { high: '高风险', medium: '中风险', low: '低风险' }
  return map[level] || level
}

function refreshData() {
  loadDistribution()
  loadRadar()
  loadRanking()
  loadAchievement()
  loadPredictions()
}

function viewStudentAnalysis(student) {
  router.push(`/courses/${courseId}/student/${student.student_id}`)
}

function handleResize() {
  distributionChart?.resize()
  radarChart?.resize()
  achievementChart?.resize()
}

onMounted(() => {
  loadCourseInfo()
  loadDistribution()
  loadRadar()
  loadRanking()
  loadAchievement()
  loadPredictions()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  distributionChart?.dispose()
  radarChart?.dispose()
  achievementChart?.dispose()
})
</script>

<style lang="scss" scoped>
.course-analysis-container {
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
  overflow-x: hidden;
  
  .course-header-card {
    background: linear-gradient(135deg, #409EFF 0%, #66b1ff 50%, #a0cfff 100%);
    border-radius: 16px;
    padding: 30px 40px;
    color: #fff;
    margin-bottom: 20px;
    
    .header-content {
      display: flex;
      justify-content: space-between;
      align-items: center;
    }
    
    .course-name {
      font-size: 24px;
      font-weight: 700;
      margin-bottom: 8px;
    }
    
    .course-meta {
      font-size: 14px;
      opacity: 0.9;
      
      span {
        margin-right: 20px;
      }
    }
  }
  
  .stat-row {
    margin-bottom: 20px;
    
    .stat-card {
      border-radius: 12px;
      padding: 24px;
      color: #fff;
      margin-bottom: 20px;
      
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
  }
  
  .chart-container {
    height: 350px;
  }
  
  .rank-badge {
    display: inline-block;
    width: 28px;
    height: 28px;
    line-height: 28px;
    text-align: center;
    border-radius: 50%;
    font-weight: 600;
    font-size: 12px;
    
    &.rank-1 {
      background: linear-gradient(135deg, #FFD700, #FFA500);
      color: #fff;
    }
    
    &.rank-2 {
      background: linear-gradient(135deg, #C0C0C0, #A0A0A0);
      color: #fff;
    }
    
    &.rank-3 {
      background: linear-gradient(135deg, #CD7F32, #8B4513);
      color: #fff;
    }
  }
  
  .score {
    font-weight: 600;
    color: #409EFF;
  }
  
  .risk-stats {
    display: flex;
    gap: 12px;
  }
  
  .text-danger {
    color: #F56C6C;
  }
  
  .range-text {
    font-size: 13px;
    color: #909399;
  }
}
</style>
