<template>
  <div class="dashboard-container">
    <!-- 欢迎区域 -->
    <div class="welcome-section">
      <div class="welcome-content">
        <h1 class="welcome-title">
          {{ greeting }}，{{ userStore.user?.name }}！
        </h1>
        <p class="welcome-subtitle">
          {{ userStore.isTeacher ? '今天有新的教学任务等待处理' : '今天继续加油学习吧' }}
        </p>
      </div>
      <div class="welcome-illustration">
        <el-icon :size="80" color="rgba(255,255,255,0.3)"><DataAnalysis /></el-icon>
      </div>
    </div>
    
    <!-- 统计卡片 -->
    <el-row :gutter="20" class="stat-row">
      <el-col :xs="24" :sm="12" :md="6" v-for="(stat, index) in stats" :key="index">
        <div class="stat-card" :style="{ background: stat.gradient }">
          <div class="stat-content">
            <div class="stat-value">{{ stat.value }}</div>
            <div class="stat-label">{{ stat.label }}</div>
          </div>
          <div class="stat-icon">
            <el-icon :size="48"><component :is="stat.icon" /></el-icon>
          </div>
        </div>
      </el-col>
    </el-row>
    
    <!-- 教师特有的图表区域 -->
    <el-row :gutter="20" v-if="userStore.isTeacher" class="chart-row">
      <!-- 成绩分布饼图 -->
      <el-col :xs="24" :lg="12">
        <div class="card chart-card">
          <div class="card-header">
            <span class="title">全部课程成绩分布</span>
            <el-select v-model="selectedCourseId" placeholder="选择课程" size="small" style="width: 180px" @change="loadCourseChartData">
              <el-option label="全部课程" :value="0" />
              <el-option v-for="c in courses" :key="c.id" :label="c.name" :value="c.id" />
            </el-select>
          </div>
          <div class="chart-container" ref="pieChartRef"></div>
        </div>
      </el-col>
      
      <!-- 考核项平均分雷达图 -->
      <el-col :xs="24" :lg="12">
        <div class="card chart-card">
          <div class="card-header">
            <span class="title">各考核项平均分</span>
          </div>
          <div class="chart-container" ref="radarChartRef"></div>
        </div>
      </el-col>
    </el-row>
    
    <!-- 主内容区 -->
    <el-row :gutter="20">
      <!-- 左侧 -->
      <el-col :xs="24" :lg="16">
        <!-- 快捷操作 -->
        <div class="card quick-actions">
          <div class="card-header">
            <span class="title">快捷操作</span>
          </div>
          <div class="action-grid">
            <template v-if="userStore.isTeacher">
              <div class="action-item" @click="$router.push('/courses')">
                <div class="action-icon" style="background: linear-gradient(135deg, #409EFF, #66b1ff)">
                  <el-icon :size="24"><Plus /></el-icon>
                </div>
                <span>新建课程</span>
              </div>
              <div class="action-item" @click="$router.push('/courses')">
                <div class="action-icon" style="background: linear-gradient(135deg, #67C23A, #85ce61)">
                  <el-icon :size="24"><EditPen /></el-icon>
                </div>
                <span>录入成绩</span>
              </div>
              <div class="action-item" @click="$router.push('/warnings')">
                <div class="action-icon" style="background: linear-gradient(135deg, #E6A23C, #ebb563)">
                  <el-icon :size="24"><Bell /></el-icon>
                </div>
                <span>查看预警</span>
              </div>
              <div class="action-item" @click="$router.push('/templates')">
                <div class="action-icon" style="background: linear-gradient(135deg, #909399, #a6a9ad)">
                  <el-icon :size="24"><Document /></el-icon>
                </div>
                <span>考核模板</span>
              </div>
            </template>
            <template v-else>
              <div class="action-item" @click="$router.push('/my-courses')">
                <div class="action-icon" style="background: linear-gradient(135deg, #409EFF, #66b1ff)">
                  <el-icon :size="24"><Reading /></el-icon>
                </div>
                <span>我的课程</span>
              </div>
              <div class="action-item" @click="$router.push('/my-grades')">
                <div class="action-icon" style="background: linear-gradient(135deg, #67C23A, #85ce61)">
                  <el-icon :size="24"><Ticket /></el-icon>
                </div>
                <span>查看成绩</span>
              </div>
              <div class="action-item" @click="$router.push('/my-report')">
                <div class="action-icon" style="background: linear-gradient(135deg, #E6A23C, #ebb563)">
                  <el-icon :size="24"><TrendCharts /></el-icon>
                </div>
                <span>学情报告</span>
              </div>
              <div class="action-item" @click="$router.push('/messages')">
                <div class="action-icon" style="background: linear-gradient(135deg, #F56C6C, #f78989)">
                  <el-icon :size="24"><Message /></el-icon>
                </div>
                <span>消息通知</span>
              </div>
            </template>
          </div>
        </div>
        
        <!-- 课程列表 -->
        <div class="card course-list">
          <div class="card-header">
            <span class="title">{{ userStore.isTeacher ? '我的课程' : '已选课程' }}</span>
            <el-button type="primary" link @click="$router.push(userStore.isTeacher ? '/courses' : '/my-courses')">
              查看全部 <el-icon><ArrowRight /></el-icon>
            </el-button>
          </div>
          <div v-if="courses.length" class="course-grid">
            <div 
              v-for="course in courses.slice(0, 4)" 
              :key="course.id" 
              class="course-item"
              @click="handleCourseClick(course)"
            >
              <div class="course-info">
                <h3 class="course-name">{{ course.name }}</h3>
                <p class="course-code">{{ course.code || '暂无课程代码' }}</p>
              </div>
              <div class="course-meta">
                <span v-if="userStore.isTeacher">
                  <el-icon><User /></el-icon>
                  {{ course.student_count || 0 }}人
                </span>
                <span>
                  <el-icon><Calendar /></el-icon>
                  {{ course.semester || '未设置' }}
                </span>
              </div>
            </div>
          </div>
          <el-empty v-else description="暂无课程数据" />
        </div>
      </el-col>
      
      <!-- 右侧 -->
      <el-col :xs="24" :lg="8">
        <!-- 教师：预警学生列表 -->
        <div class="card warning-students" v-if="userStore.isTeacher">
          <div class="card-header">
            <span class="title">预警学生</span>
            <el-button type="primary" link @click="$router.push('/warnings')">
              查看全部 <el-icon><ArrowRight /></el-icon>
            </el-button>
          </div>
          <div class="warning-list">
            <div v-for="student in warningStudents" :key="student.id || student.name" class="warning-item">
              <div class="student-avatar">{{ student.name?.charAt(0) }}</div>
              <div class="student-info">
                <span class="name">{{ student.name }}</span>
                <span class="reason">{{ student.reason }}</span>
              </div>
              <el-tag type="danger" size="small">预警</el-tag>
            </div>
            <el-empty v-if="!warningStudents.length" description="暂无预警学生" :image-size="60" />
          </div>
        </div>
        
        <!-- 通知公告 -->
        <div class="card notifications">
          <div class="card-header">
            <span class="title">最新通知</span>
            <el-badge :value="unreadCount" :max="99" v-if="unreadCount">
              <el-button type="primary" link @click="$router.push('/messages')">
                查看全部
              </el-button>
            </el-badge>
          </div>
          <div class="notification-list">
            <div 
              v-for="notice in notifications" 
              :key="notice.id || notice.title"
              class="notification-item"
            >
              <div class="notice-icon" :class="notice.type">
                <el-icon v-if="notice.type === 'warning'"><WarningFilled /></el-icon>
                <el-icon v-else><Bell /></el-icon>
              </div>
              <div class="notice-content">
                <p class="notice-title">{{ notice.title }}</p>
                <span class="notice-time">{{ notice.time }}</span>
              </div>
            </div>
            <el-empty v-if="!notifications.length" description="暂无通知" :image-size="60" />
          </div>
        </div>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '@/stores/user'
import { getCourses } from '@/api/course'
import { getGradeDistribution, getRadarData, getStudentReport } from '@/api/analysis'
import { getWarningRecords } from '@/api/warning'
import { getMessages, getUnreadCount } from '@/api/message'
import { getTemplates } from '@/api/template'
import * as echarts from 'echarts'
import {
  DataAnalysis, Plus, EditPen, Bell, Document,
  Reading, Ticket, TrendCharts, Message, ArrowRight,
  User, Calendar, WarningFilled, Collection
} from '@element-plus/icons-vue'

const router = useRouter()
const userStore = useUserStore()

const courses = ref([])
const unreadCount = ref(0)
const selectedCourseId = ref(0)

// 图表相关
const pieChartRef = ref(null)
const radarChartRef = ref(null)
let pieChart = null
let radarChart = null

// 预警学生数据 - 从API获取
const warningStudents = ref([])

// 通知数据 - 从API获取
const notifications = ref([])

// 模板数量 - 从API获取
const templateCount = ref(0)

// 学生统计数据 - 从API获取
const studentAvgScore = ref('-')
const studentRank = ref('-')

const greeting = computed(() => {
  const hour = new Date().getHours()
  if (hour < 12) return '上午好'
  if (hour < 18) return '下午好'
  return '晚上好'
})

const stats = computed(() => {
  if (userStore.isTeacher) {
    return [
      { label: '课程总数', value: courses.value.length, icon: 'Collection', gradient: 'linear-gradient(135deg, #409EFF 0%, #66b1ff 100%)' },
      { label: '学生总数', value: courses.value.reduce((sum, c) => sum + (c.student_count || 0), 0), icon: 'User', gradient: 'linear-gradient(135deg, #67C23A 0%, #85ce61 100%)' },
      { label: '待处理预警', value: warningStudents.value.length, icon: 'Bell', gradient: 'linear-gradient(135deg, #E6A23C 0%, #ebb563 100%)' },
      { label: '考核模板', value: templateCount.value, icon: 'Document', gradient: 'linear-gradient(135deg, #909399 0%, #a6a9ad 100%)' }
    ]
  } else {
    return [
      { label: '已选课程', value: courses.value.length, icon: 'Reading', gradient: 'linear-gradient(135deg, #409EFF 0%, #66b1ff 100%)' },
      { label: '平均成绩', value: studentAvgScore.value, icon: 'TrendCharts', gradient: 'linear-gradient(135deg, #67C23A 0%, #85ce61 100%)' },
      { label: '班级排名', value: studentRank.value, icon: 'Medal', gradient: 'linear-gradient(135deg, #E6A23C 0%, #ebb563 100%)' },
      { label: '未读消息', value: unreadCount.value, icon: 'Message', gradient: 'linear-gradient(135deg, #F56C6C 0%, #f78989 100%)' }
    ]
  }
})

function handleCourseClick(course) {
  if (userStore.isTeacher) {
    router.push(`/courses/${course.id}`)
  } else {
    router.push('/my-grades')
  }
}

async function loadCourses() {
  try {
    const res = await getCourses({ page: 1, page_size: 10 })
    if (res.code === 200) {
      courses.value = res.data.list
      // 加载图表数据
      if (userStore.isTeacher && courses.value.length > 0) {
        await nextTick()
        loadCourseChartData()
      }
      // 学生角色加载统计数据
      if (!userStore.isTeacher && courses.value.length > 0) {
        loadStudentStats()
      }
    }
  } catch (error) {
    console.error('加载课程失败', error)
  }
}

async function loadCourseChartData() {
  if (!userStore.isTeacher) return
  
  if (selectedCourseId.value === 0) {
    // 全部课程 - 汇总所有课程数据
    await loadAllCoursesChartData()
  } else {
    // 具体课程 - 调用真实 API
    await loadSingleCourseChartData(selectedCourseId.value)
  }
}

async function loadAllCoursesChartData() {
  // 汇总所有课程的分布数据
  const distributionTotal = {
    '优秀(90-100)': 0,
    '良好(80-89)': 0,
    '中等(70-79)': 0,
    '及格(60-69)': 0,
    '不及格(0-59)': 0
  }
  const radarDataMap = {}
  let hasData = false
  
  for (const course of courses.value) {
    try {
      const [distRes, radarRes] = await Promise.all([
        getGradeDistribution(course.id),
        getRadarData(course.id)
      ])
      
      if (distRes.code === 200 && distRes.data.distribution) {
        hasData = true
        Object.entries(distRes.data.distribution).forEach(([key, val]) => {
          if (distributionTotal[key] !== undefined) {
            distributionTotal[key] += val
          }
        })
      }
      
      if (radarRes.code === 200 && radarRes.data.items) {
        radarRes.data.items.forEach(item => {
          if (!radarDataMap[item.name]) {
            radarDataMap[item.name] = { total: 0, count: 0 }
          }
          radarDataMap[item.name].total += item.score_rate
          radarDataMap[item.name].count += 1
        })
      }
    } catch (e) {
      console.error('加载课程数据失败', course.id, e)
    }
  }
  
  if (hasData) {
    drawPieChart(distributionTotal)
    const radarItems = Object.entries(radarDataMap).map(([name, data]) => ({
      name,
      score_rate: data.count > 0 ? Math.round(data.total / data.count) : 0
    }))
    if (radarItems.length > 0) {
      drawRadarChart(radarItems)
    } else {
      drawRadarChartEmpty()
    }
  } else {
    drawPieChartEmpty()
    drawRadarChartEmpty()
  }
}

async function loadSingleCourseChartData(courseId) {
  try {
    const [distRes, radarRes] = await Promise.all([
      getGradeDistribution(courseId),
      getRadarData(courseId)
    ])
    
    if (distRes.code === 200 && distRes.data.distribution) {
      drawPieChart(distRes.data.distribution)
    } else {
      drawPieChartEmpty()
    }
    
    if (radarRes.code === 200 && radarRes.data.items && radarRes.data.items.length > 0) {
      drawRadarChart(radarRes.data.items)
    } else {
      drawRadarChartEmpty()
    }
  } catch (e) {
    console.error('加载课程图表数据失败', e)
    drawPieChartEmpty()
    drawRadarChartEmpty()
  }
}

function drawPieChart(distribution) {
  if (!pieChartRef.value) return
  
  if (pieChart) {
    pieChart.dispose()
  }
  pieChart = echarts.init(pieChartRef.value)
  
  const data = Object.entries(distribution).map(([name, value]) => ({ name, value }))
  
  pieChart.setOption({
    tooltip: {
      trigger: 'item',
      formatter: '{b}: {c}人 ({d}%)'
    },
    legend: {
      orient: 'vertical',
      right: '5%',
      top: 'center'
    },
    color: ['#67C23A', '#409EFF', '#E6A23C', '#F56C6C', '#909399'],
    series: [{
      type: 'pie',
      radius: ['40%', '70%'],
      center: ['40%', '50%'],
      avoidLabelOverlap: false,
      itemStyle: {
        borderRadius: 10,
        borderColor: '#fff',
        borderWidth: 2
      },
      label: { show: false, position: 'center' },
      emphasis: {
        label: { show: true, fontSize: 18, fontWeight: 'bold' }
      },
      labelLine: { show: false },
      data
    }]
  })
}

function drawRadarChart(items) {
  if (!radarChartRef.value) return
  
  if (radarChart) {
    radarChart.dispose()
  }
  radarChart = echarts.init(radarChartRef.value)
  
  radarChart.setOption({
    tooltip: {},
    radar: {
      indicator: items.map(item => ({ name: item.name, max: 100 }))
    },
    series: [{
      type: 'radar',
      data: [{
        value: items.map(item => item.score_rate),
        name: '得分率',
        areaStyle: { color: 'rgba(64, 158, 255, 0.3)' },
        lineStyle: { color: '#409EFF', width: 2 },
        itemStyle: { color: '#409EFF' }
      }]
    }]
  })
}

// 显示空图表（无数据时）
function drawPieChartEmpty() {
  if (!pieChartRef.value) return
  if (pieChart) pieChart.dispose()
  pieChart = echarts.init(pieChartRef.value)
  pieChart.setOption({
    tooltip: { trigger: 'item', formatter: '{b}: {c}人 ({d}%)' },
    legend: { orient: 'vertical', right: '5%', top: 'center' },
    color: ['#67C23A', '#409EFF', '#E6A23C', '#F56C6C', '#909399'],
    series: [{
      type: 'pie', 
      radius: ['40%', '70%'], 
      center: ['40%', '50%'],
      itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
      label: { 
        show: true, 
        position: 'center', 
        formatter: '暂无数据', 
        fontSize: 14, 
        color: '#909399',
        fontWeight: 'normal'
      },
      emphasis: { label: { show: true, fontSize: 18, fontWeight: 'bold' }},
      data: [
        { name: '优秀(90-100)', value: 0 },
        { name: '良好(80-89)', value: 0 },
        { name: '中等(70-79)', value: 0 },
        { name: '及格(60-69)', value: 0 },
        { name: '不及格(0-59)', value: 0 }
      ]
    }]
  })
}

function drawRadarChartEmpty() {
  if (!radarChartRef.value) return
  if (radarChart) radarChart.dispose()
  radarChart = echarts.init(radarChartRef.value)
  radarChart.setOption({
    tooltip: {},
    radar: {
      indicator: [{ name: '暂无数据', max: 100 }]
    },
    series: [{ 
      type: 'radar', 
      data: [{ 
        value: [0], 
        name: '得分率',
        areaStyle: { color: 'rgba(64, 158, 255, 0.3)' },
        lineStyle: { color: '#409EFF', width: 2 }, 
        itemStyle: { color: '#409EFF' }
      }]
    }]
  })
}

// 加载预警学生
async function loadWarningStudents() {
  if (!userStore.isTeacher) return
  try {
    const res = await getWarningRecords({ status: 'pending', page_size: 5 })
    if (res.code === 200) {
      warningStudents.value = res.data.list.map(record => ({
        id: record.id,
        name: record.student_name,
        reason: record.rule_name || record.details || '预警'
      }))
    }
  } catch (error) {
    console.error('加载预警学生失败', error)
  }
}

// 加载通知
async function loadNotifications() {
  try {
    const res = await getMessages({ skip: 0, limit: 5 })
    if (res.code === 200) {
      notifications.value = res.data.list.map(msg => ({
        id: msg.id,
        title: msg.title || msg.content || '通知',
        type: msg.type || 'notice',
        time: formatTime(msg.created_at)
      }))
    }
  } catch (error) {
    console.error('加载通知失败', error)
  }
}

// 加载未读数量
async function loadUnreadCount() {
  try {
    const res = await getUnreadCount()
    if (res.code === 200) {
      unreadCount.value = res.data.count || 0
    }
  } catch (error) {
    console.error('加载未读数量失败', error)
  }
}

// 加载模板数量
async function loadTemplateCount() {
  if (!userStore.isTeacher) return
  try {
    const res = await getTemplates()
    if (res.code === 200) {
      templateCount.value = Array.isArray(res.data) ? res.data.length : 0
    }
  } catch (error) {
    console.error('加载模板数量失败', error)
  }
}

// 加载学生统计数据
async function loadStudentStats() {
  if (userStore.isTeacher) return
  if (courses.value.length === 0) return
  
  try {
    // 获取第一个课程的报告来计算平均成绩和排名
    const courseId = courses.value[0].id
    const res = await getStudentReport(userStore.user.id, courseId)
    if (res.code === 200 && res.data.courses && res.data.courses.length > 0) {
      const courseData = res.data.courses[0]
      studentAvgScore.value = courseData.student_total ? courseData.student_total.toFixed(1) : '-'
      studentRank.value = courseData.rank || '-'
    }
  } catch (error) {
    console.error('加载学生统计数据失败', error)
  }
}

// 格式化时间
function formatTime(timeStr) {
  if (!timeStr) return '刚刚'
  const now = new Date()
  const time = new Date(timeStr)
  const diff = now - time
  const hours = Math.floor(diff / (1000 * 60 * 60))
  const days = Math.floor(hours / 24)
  
  if (days > 0) return `${days}天前`
  if (hours > 0) return `${hours}小时前`
  const minutes = Math.floor(diff / (1000 * 60))
  if (minutes > 0) return `${minutes}分钟前`
  return '刚刚'
}

function handleResize() {
  pieChart?.resize()
  radarChart?.resize()
}

onMounted(() => {
  loadCourses()
  loadWarningStudents()
  loadNotifications()
  loadUnreadCount()
  loadTemplateCount()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  window.removeEventListener('resize', handleResize)
  pieChart?.dispose()
  radarChart?.dispose()
})
</script>

<style lang="scss" scoped>
.dashboard-container {
  animation: fadeIn 0.5s ease;
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
  overflow-x: hidden;
}

.welcome-section {
  background: linear-gradient(135deg, #409EFF 0%, #66b1ff 50%, #a0cfff 100%);
  border-radius: 16px;
  padding: 30px 40px;
  color: #fff;
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  position: relative;
  overflow: hidden;
  
  &::before {
    content: '';
    position: absolute;
    top: -50%;
    right: -10%;
    width: 300px;
    height: 300px;
    background: rgba(255, 255, 255, 0.1);
    border-radius: 50%;
  }
  
  .welcome-content {
    position: relative;
    z-index: 1;
    
    .welcome-title {
      font-size: 28px;
      font-weight: 700;
      margin-bottom: 8px;
    }
    
    .welcome-subtitle {
      font-size: 14px;
      opacity: 0.9;
    }
  }
}

.stat-row {
  margin-bottom: 20px;
  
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
    transition: transform 0.3s ease;
    
    &:hover {
      transform: translateY(-4px);
    }
    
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

.chart-row {
  margin-bottom: 20px;
  
  .chart-card {
    .chart-container {
      height: 280px;
    }
  }
}

.card {
  background: #fff;
  border-radius: 12px;
  padding: 20px;
  margin-bottom: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  
  .card-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
    
    .title {
      font-size: 16px;
      font-weight: 600;
      color: #303133;
    }
  }
}

.quick-actions {
  .action-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 20px;
    
    @media (max-width: 768px) {
      grid-template-columns: repeat(2, 1fr);
    }
    
    .action-item {
      display: flex;
      flex-direction: column;
      align-items: center;
      gap: 12px;
      padding: 20px;
      border-radius: 12px;
      cursor: pointer;
      transition: all 0.3s;
      
      &:hover {
        background: #f5f7fa;
        transform: translateY(-2px);
      }
      
      .action-icon {
        width: 56px;
        height: 56px;
        border-radius: 14px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #fff;
      }
      
      span {
        font-size: 14px;
        color: #606266;
      }
    }
  }
}

.course-list {
  .course-grid {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: 16px;
    
    @media (max-width: 768px) {
      grid-template-columns: 1fr;
    }
    
    .course-item {
      padding: 20px;
      border: 1px solid #ebeef5;
      border-radius: 12px;
      cursor: pointer;
      transition: all 0.3s;
      
      &:hover {
        border-color: #409EFF;
        box-shadow: 0 4px 16px rgba(64, 158, 255, 0.15);
      }
      
      .course-info {
        margin-bottom: 12px;
        
        .course-name {
          font-size: 16px;
          font-weight: 600;
          color: #303133;
          margin-bottom: 4px;
        }
        
        .course-code {
          font-size: 12px;
          color: #909399;
        }
      }
      
      .course-meta {
        display: flex;
        gap: 16px;
        font-size: 12px;
        color: #909399;
        
        span {
          display: flex;
          align-items: center;
          gap: 4px;
        }
      }
    }
  }
}

.warning-students {
  .warning-list {
    .warning-item {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 12px 0;
      border-bottom: 1px solid #f0f2f5;
      
      &:last-child {
        border-bottom: none;
      }
      
      .student-avatar {
        width: 40px;
        height: 40px;
        background: linear-gradient(135deg, #F56C6C, #f78989);
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #fff;
        font-weight: 600;
        flex-shrink: 0;
      }
      
      .student-info {
        flex: 1;
        display: flex;
        flex-direction: column;
        gap: 4px;
        
        .name {
          font-size: 14px;
          font-weight: 500;
          color: #303133;
        }
        
        .reason {
          font-size: 12px;
          color: #909399;
        }
      }
    }
  }
}

.notifications {
  .notification-list {
    .notification-item {
      display: flex;
      align-items: flex-start;
      gap: 12px;
      padding: 12px 0;
      border-bottom: 1px solid #f0f2f5;
      
      &:last-child {
        border-bottom: none;
      }
      
      .notice-icon {
        width: 36px;
        height: 36px;
        border-radius: 8px;
        display: flex;
        align-items: center;
        justify-content: center;
        background: #f5f7fa;
        color: #909399;
        flex-shrink: 0;
        
        &.warning {
          background: #fef0f0;
          color: #F56C6C;
        }
      }
      
      .notice-content {
        flex: 1;
        
        .notice-title {
          font-size: 14px;
          color: #303133;
          margin-bottom: 4px;
          line-height: 1.4;
        }
        
        .notice-time {
          font-size: 12px;
          color: #c0c4cc;
        }
      }
    }
  }
}

.system-info {
  .info-list {
    .info-item {
      display: flex;
      justify-content: space-between;
      padding: 12px 0;
      border-bottom: 1px solid #f0f2f5;
      
      &:last-child {
        border-bottom: none;
      }
      
      .info-label {
        color: #909399;
        font-size: 14px;
      }
      
      .info-value {
        color: #303133;
        font-size: 14px;
        font-weight: 500;
      }
    }
  }
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(10px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}
</style>
