<template>
  <div class="grade-entry-container">
    <!-- 头部信息栏 -->
    <div class="header-card">
      <div class="header-content">
        <div class="header-left">
          <el-button @click="goBack" circle :icon="ArrowLeft" class="back-btn" />
          <div class="title-section">
            <h1 class="page-title">成绩录入</h1>
            <div class="course-meta">
              <span class="course-name">{{ courseName }}</span>
              <el-tag size="small" type="info" class="term-tag">2025-2026-1</el-tag>
            </div>
          </div>
        </div>
        
        <div class="header-right">
          <div class="display-mode">
            <span class="label">显示模式：</span>
            <el-radio-group v-model="gradeDisplayMode" size="small">
              <el-radio-button label="score">百分制</el-radio-button>
              <el-radio-button label="grade">等级制</el-radio-button>
            </el-radio-group>
          </div>
          
          <el-divider direction="vertical" />
          
          <div class="action-btns">
            <el-button @click="openExportDialog" plain>
              <el-icon><Download /></el-icon>导出成绩单
            </el-button>
            <el-button type="primary" @click="saveAllGrades" :loading="saving">
              <el-icon><Check /></el-icon>一键保存
            </el-button>
          </div>
        </div>
      </div>
      
      <!-- 考核项目导航 -->
      <div class="assessment-nav">
        <div class="nav-scroll">
          <!-- 考勤Tab -->
          <div 
            class="nav-item attendance-item"
            :class="{ active: activeTab === 'attendance' }"
            @click="activeTab = 'attendance'"
          >
            <div class="item-name">考勤成绩</div>
            <div class="item-meta">
              <span>出勤率统计</span>
            </div>
          </div>
          
          <div 
            v-for="item in assessmentItems"
            :key="item.id"
            class="nav-item"
            :class="{ active: activeTab === String(item.id) }"
            @click="activeTab = String(item.id)"
          >
            <div class="item-name">{{ item.name }}</div>
            <div class="item-meta">
              <span class="weight">权重 {{ item.weight }}%</span>
              <span class="max-score">满分 {{ item.max_score }}</span>
            </div>
          </div>
          
          <div 
            class="nav-item total-item"
            :class="{ active: activeTab === 'total' }"
            @click="activeTab = 'total'"
          >
            <div class="item-name">总评成绩</div>
            <div class="item-meta">
              <span>自动计算</span>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 主内容区 -->
    <div class="main-content">
      <!-- 考勤模式 -->
      <template v-if="activeTab === 'attendance'">
        <div class="content-header">
          <div class="info-block">
            <el-alert
              title="考勤管理：点击添加考勤创建新的签到记录，点击单元格可切换出勤状态。"
              type="info"
              show-icon
              :closable="false"
            />
          </div>
          <div class="stat-block">
            <el-button type="primary" size="small" @click="showAddAttendanceDialog">
              <el-icon><Plus /></el-icon>添加考勤
            </el-button>
          </div>
        </div>
        
        <div class="table-card">
          <el-table
            :data="attendanceMatrix"
            stripe
            v-loading="attendanceLoading"
            style="width: 100%"
            :header-cell-style="{ background: '#f5f7fa', color: '#606266' }"
          >
            <el-table-column prop="student_username" label="学号" width="130" fixed />
            <el-table-column prop="student_name" label="姓名" width="100" fixed />
            <el-table-column prop="attendance_rate" label="出勤率" width="100" fixed>
              <template #default="{ row }">
                <span :class="getAttendanceRateClass(row.attendance_rate)">{{ row.attendance_rate }}%</span>
              </template>
            </el-table-column>
            <el-table-column
              v-for="session in attendanceSessions"
              :key="session.id"
              :label="session.name"
              width="100"
              align="center"
            >
              <template #header>
                <div class="session-header">
                  <span>{{ session.name }}</span>
                  <el-button type="danger" link size="small" @click.stop="deleteSession(session)">
                    <el-icon><Delete /></el-icon>
                  </el-button>
                </div>
              </template>
              <template #default="{ row }">
                <el-icon 
                  :color="getAttendanceStatusColor(row.records[session.id])"
                  class="attendance-icon"
                  @click="toggleAttendanceStatus(row, session.id)"
                >
                  <component :is="getAttendanceStatusIcon(row.records[session.id])" />
                </el-icon>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </template>
      
      <!-- 成绩录入模式 -->
      <template v-else>
        <div class="content-header" v-if="activeTab !== 'total'">
          <div class="info-block">
            <el-alert
              v-if="gradeDisplayMode === 'grade'"
              title="等级制视图：本页以大号等级展示成绩，括号内保留原始分/满分对照。若要录入或修改分数，请切回「百分制」。等级由得分率换算：A≥90% / B≥80% / C≥70% / D≥60% / F<60%。"
              type="warning"
              show-icon
              :closable="false"
            />
            <el-alert
              v-else
              title="成绩录入说明：分数须在 0～该项满分 之间；超出范围将提示重新输入。支持回车切换下一行，修改后点击一键保存生效。"
              type="info"
              show-icon
              :closable="false"
            />
          </div>
          <div class="stat-block">
            目标分：<span class="highlight">{{ currentAssessment?.target_score ?? '-' }}</span>
            <el-divider direction="vertical" />
            已录入：<span class="highlight">{{ filledCount }}/{{ studentsData.length }}</span>
          </div>
        </div>

        <div class="table-card">
          <el-table
            :data="tableData"
            stripe
            v-loading="loading"
            highlight-current-row
            style="width: 100%"
            :header-cell-style="{ background: '#f5f7fa', color: '#606266' }"
          >
            <el-table-column type="index" label="序号" width="70" align="center" fixed />
            <el-table-column prop="student_username" label="学号" width="130" fixed sortable />
            <el-table-column prop="student_name" label="姓名" width="100" fixed>
              <template #default="{ row }">
                 <div class="student-name-col">
                  <el-avatar :size="24" :style="{ background: getAvatarColor(row.student_username) }" class="student-avatar">
                    {{ row.student_name?.charAt(0) }}
                  </el-avatar>
                  <span>{{ row.student_name }}</span>
                 </div>
              </template>
            </el-table-column>
            
            <!-- 录入模式 -->
            <template v-if="activeTab !== 'total'">
            <el-table-column min-width="200">
              <template #header>
                <span>{{ gradeDisplayMode === 'score' ? '成绩（百分制）' : '成绩（等级制）' }}</span>
              </template>
              <template #default="{ row }">
                <div class="score-input-wrapper">
                  <template v-if="gradeDisplayMode === 'score'">
                    <el-input-number
                      v-model="row.currentScore"
                      :precision="1"
                      :step="1"
                      controls-position="right"
                      style="width: 160px"
                      @change="(val) => onScoreChange(row, val)"
                      placeholder="请输入"
                    />
                  </template>
                  <template v-else>
                    <el-tag
                      v-if="row.currentScore !== null && row.currentScore !== undefined"
                      :type="getGradeTagType(row.currentScore, currentAssessment?.max_score)"
                      effect="dark"
                      round
                      size="large"
                      class="grade-mode-tag"
                    >
                      {{ scoreToGrade(row.currentScore, currentAssessment?.max_score) }}
                    </el-tag>
                    <span v-else class="empty-text">-</span>
                    <span v-if="row.currentScore !== null && row.currentScore !== undefined" class="grade-mode-raw-score">
                      （原始分 {{ row.currentScore }} / {{ currentAssessment?.max_score ?? '-' }}）
                    </span>
                  </template>
                  <span class="modified-dot" v-if="modifiedRows.has(row.student_id)"></span>
                </div>
              </template>
            </el-table-column>

            <el-table-column v-if="gradeDisplayMode === 'score'" label="换算等级" width="120" align="center">
              <template #default="{ row }">
                <el-tag :type="getGradeTagType(row.currentScore, currentAssessment?.max_score)" effect="dark" round v-if="row.currentScore !== null">
                  {{ scoreToGrade(row.currentScore, currentAssessment?.max_score) }}
                </el-tag>
                <span v-else class="empty-text">-</span>
              </template>
            </el-table-column>
            
            <el-table-column label="状态" width="120" align="center">
              <template #default="{ row }">
                 <el-icon v-if="modifiedRows.has(row.student_id)" color="#E6A23C"><warning /></el-icon>
                 <el-icon v-else-if="row.currentScore !== null" color="#67C23A"><CircleCheckFilled /></el-icon>
                 <span v-else class="empty-text">待录入</span>
              </template>
            </el-table-column>
          </template>
          
          <!-- 总览模式 -->
          <template v-else>
            <el-table-column
              v-for="item in assessmentItems"
              :key="item.id"
              :label="item.name"
              min-width="110"
              align="center"
            >
              <template #header>
                <div class="col-header">
                  <span>{{ item.name }}</span>
                  <span class="sub-text">{{ item.weight }}%</span>
                </div>
              </template>
              <template #default="{ row }">
                <div class="score-cell">
                  <span v-if="gradeDisplayMode === 'score'" :class="getScoreClass(row.grades[item.id]?.score, item.max_score)">
                    {{ row.grades[item.id]?.score ?? '-' }}
                  </span>
                  <el-tag v-else :type="getGradeTagType(row.grades[item.id]?.score, item.max_score)" size="small">
                    {{ scoreToGrade(row.grades[item.id]?.score, item.max_score) }}
                  </el-tag>
                </div>
              </template>
            </el-table-column>
            
            <el-table-column label="总评成绩" width="140" fixed="right" align="center" sortable prop="total_score">
              <template #default="{ row }">
                <div class="total-score-wrapper">
                  <span class="score-value" v-if="gradeDisplayMode === 'score'">
                    {{ row.total_score ?? '-' }}
                  </span>
                  <el-tag v-else :type="getGradeTagType(row.total_score, maxTotalWeighted)" effect="dark">
                    {{ scoreToGrade(row.total_score, maxTotalWeighted) }}
                  </el-tag>
                </div>
              </template>
            </el-table-column>
            
            <el-table-column label="排名" width="80" fixed="right" align="center" sortable prop="rank">
              <template #default="{ row }">
                <div class="rank-badge" :class="'rank-' + row.rank" v-if="row.rank <= 3">{{ row.rank }}</div>
                <span v-else>{{ row.rank || '-' }}</span>
              </template>
            </el-table-column>
          </template>
        </el-table>
        </div>
      </template>
    </div>
    
    <!-- 导出成绩单对话框 -->
    <el-dialog v-model="exportDialogVisible" title="导出成绩单" width="500px">
      <el-form :model="exportForm" label-width="100px">
        <el-form-item label="班级筛选">
          <el-select v-model="exportForm.class_name" placeholder="全部班级" clearable style="width: 100%">
            <el-option v-for="c in classNames" :key="c" :label="c" :value="c" />
          </el-select>
        </el-form-item>
        <el-form-item label="预警状态">
          <el-radio-group v-model="exportForm.warning_status">
            <el-radio label="any">全部</el-radio>
            <el-radio label="warning">仅有预警</el-radio>
            <el-radio label="safe">仅无预警</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="附加列">
          <el-checkbox v-model="exportForm.include_evaluation">包含教师评语</el-checkbox>
          <el-checkbox v-model="exportForm.include_remark">包含成绩备注</el-checkbox>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="exportDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="exporting" @click="confirmExport">导出</el-button>
      </template>
    </el-dialog>
    
    <!-- 添加考勤对话框 -->
    <el-dialog v-model="attendanceDialogVisible" title="添加考勤" width="400px">
      <el-form :model="attendanceForm" label-width="80px">
        <el-form-item label="签到名称" required>
          <el-input v-model="attendanceForm.name" placeholder="如：第1次签到" />
        </el-form-item>
        <el-form-item label="签到时间" required>
          <el-date-picker
            v-model="attendanceForm.session_time"
            type="datetime"
            placeholder="选择签到时间"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="描述">
          <el-input v-model="attendanceForm.description" type="textarea" :rows="2" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="attendanceDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitAttendance">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, watch, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Download, Check, ArrowLeft, Warning, CircleCheckFilled, Plus, Delete, CircleCheck, CircleClose, Clock } from '@element-plus/icons-vue'
import { getCourseDetail } from '@/api/course'
import { getCourseAssessments } from '@/api/assessment'
import { getCourseGrades, batchCreateGrades, exportGrades as exportGradesApi, getCourseClassNames } from '@/api/grade'
import { 
  getAttendanceMatrix, 
  getAttendanceSessions, 
  createAttendanceSession, 
  deleteAttendanceSession,
  updateAttendanceRecords 
} from '@/api/attendance'
import { scoreToGrade, getGradeTagType, getScoreClass, computeMaxTotalScore } from '@/utils/grade'

const route = useRoute()
const router = useRouter()
const courseId = route.params.id

const courseName = ref('')
const assessmentItems = ref([])
const studentsData = ref([])
const loading = ref(false)
const saving = ref(false)
const activeTab = ref('')
const gradeDisplayMode = ref('score')
const modifiedRows = ref(new Set())

// 考勤相关
const attendanceLoading = ref(false)
const attendanceSessions = ref([])
const attendanceMatrix = ref([])
const attendanceDialogVisible = ref(false)
const attendanceForm = reactive({
  name: '',
  session_time: new Date(),
  description: ''
})

const currentAssessment = computed(() => {
  return assessmentItems.value.find(item => String(item.id) === activeTab.value)
})

/** 总评理论满分，用于总评等级换算 */
const maxTotalWeighted = computed(() => computeMaxTotalScore(assessmentItems.value))

const filledCount = computed(() => {
  if (activeTab.value === 'total') return 0
  return tableData.value.filter(row => row.currentScore !== null && row.currentScore !== undefined).length
})

// 表格数据
const tableData = computed(() => {
  if (activeTab.value === 'total') {
    return studentsData.value
  }
  
  return studentsData.value.map(student => ({
    ...student,
    currentScore: student.grades[activeTab.value]?.score ?? null,
    gradeId: student.grades[activeTab.value]?.grade_id ?? null
  }))
})

// 头像颜色生成
const avatarColors = ['#409EFF', '#67C23A', '#E6A23C', '#F56C6C', '#909399', '#36cfc9', '#9254de', '#ff7a45']
function getAvatarColor(username) {
  if (!username) return avatarColors[0]
  const index = username.charCodeAt(username.length - 1) % avatarColors.length
  return avatarColors[index]
}

function markModified(row) {
  modifiedRows.value.add(row.student_id)
}

/** 成绩录入：不静默截断，超出 [0, 满分] 时提示并恢复为已保存成绩 */
function onScoreChange(row, val) {
  const cap = currentAssessment.value?.max_score != null && currentAssessment.value.max_score > 0
    ? Number(currentAssessment.value.max_score)
    : 100
  if (val === null || val === undefined) {
    markModified(row)
    return
  }
  const num = Number(val)
  if (Number.isNaN(num) || num < 0 || num > cap) {
    ElMessage.error(`分数格式错误：请输入 0～${cap} 之间的成绩`)
    const saved = studentsData.value.find(s => s.student_id === row.student_id)?.grades[activeTab.value]?.score ?? null
    row.currentScore = saved
    modifiedRows.value.delete(row.student_id)
    return
  }
  markModified(row)
}

function goBack() {
  router.push('/courses')
}

async function loadData() {
  loading.value = true
  try {
    // 加载课程信息
    const courseRes = await getCourseDetail(courseId)
    if (courseRes.code === 200) {
      courseName.value = courseRes.data.name
    }
    
    // 加载考核项目
    const assessRes = await getCourseAssessments(courseId)
    if (assessRes.code === 200) {
      assessmentItems.value = assessRes.data.list
      if (assessmentItems.value.length > 0) {
        activeTab.value = String(assessmentItems.value[0].id)
      }
    }
    
    // 加载成绩数据
    const gradeRes = await getCourseGrades(courseId)
    if (gradeRes.code === 200) {
      studentsData.value = gradeRes.data.students
    }
  } catch (error) {
    console.error('加载数据失败', error)
  } finally {
    loading.value = false
  }
}

async function saveAllGrades() {
  if (activeTab.value === 'total') {
    ElMessage.warning('请切换到具体考核项目进行成绩录入')
    return
  }
  
  saving.value = true
  try {
    const grades = tableData.value
      .filter(row => row.currentScore !== null && row.currentScore !== undefined && modifiedRows.value.has(row.student_id))
      .map(row => ({
        student_id: row.student_id,
        score: row.currentScore
      }))
    
    if (grades.length === 0) {
      ElMessage.warning('没有检测到修改的成绩')
      return
    }

    const cap = currentAssessment.value?.max_score != null && currentAssessment.value.max_score > 0
      ? Number(currentAssessment.value.max_score)
      : 100
    for (const row of tableData.value) {
      if (!modifiedRows.value.has(row.student_id)) continue
      const v = row.currentScore
      if (v === null || v === undefined) continue
      if (Number.isNaN(Number(v)) || v < 0 || v > cap) {
        ElMessage.error(`存在无效成绩：请输入 0～${cap} 之间的分数`)
        return
      }
    }

    const res = await batchCreateGrades({
      assessment_item_id: parseInt(activeTab.value),
      grades
    })
    
    if (res.code === 200) {
      ElMessage.success(res.message)
      modifiedRows.value.clear()
      loadData() // 重新加载以更新总评
    }
  } catch (error) {
    ElMessage.error('保存失败')
  } finally {
    saving.value = false
  }
}

// 导出弹窗状态
const exportDialogVisible = ref(false)
const exporting = ref(false)
const classNames = ref([])
const exportForm = reactive({
  class_name: '',
  warning_status: 'any',
  include_evaluation: true,
  include_remark: false,
})

async function openExportDialog() {
  exportForm.class_name = ''
  exportForm.warning_status = 'any'
  exportForm.include_evaluation = true
  exportForm.include_remark = false
  try {
    const res = await getCourseClassNames(courseId)
    if (res.code === 200) {
      classNames.value = res.data.list || []
    }
  } catch (e) {
    classNames.value = []
  }
  exportDialogVisible.value = true
}

async function confirmExport() {
  exporting.value = true
  try {
    const params = {
      warning_status: exportForm.warning_status,
      include_evaluation: exportForm.include_evaluation,
      include_remark: exportForm.include_remark,
    }
    if (exportForm.class_name) params.class_name = exportForm.class_name
    
    const res = await exportGradesApi(courseId, params)
    const blob = new Blob([res], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    const ts = new Date().toISOString().slice(0, 10).replace(/-/g, '')
    const cls = exportForm.class_name ? `_${exportForm.class_name}` : ''
    link.download = `${courseName.value}${cls}_成绩单_${ts}.xlsx`
    link.click()
    window.URL.revokeObjectURL(url)
    ElMessage.success('导出成功')
    exportDialogVisible.value = false
  } catch (error) {
    ElMessage.error('导出失败')
  } finally {
    exporting.value = false
  }
}

// ========== 考勤相关函数 ==========

async function loadAttendanceData() {
  attendanceLoading.value = true
  try {
    const res = await getAttendanceMatrix(courseId)
    if (res.code === 200) {
      attendanceSessions.value = res.data.sessions
      attendanceMatrix.value = res.data.matrix
    }
  } catch (error) {
    console.error('加载考勤数据失败', error)
  } finally {
    attendanceLoading.value = false
  }
}

function showAddAttendanceDialog() {
  attendanceForm.name = `第${attendanceSessions.value.length + 1}次签到`
  attendanceForm.session_time = new Date()
  attendanceForm.description = ''
  attendanceDialogVisible.value = true
}

async function submitAttendance() {
  if (!attendanceForm.name || !attendanceForm.session_time) {
    ElMessage.warning('请填写签到名称和时间')
    return
  }
  
  try {
    const res = await createAttendanceSession({
      course_id: parseInt(courseId),
      name: attendanceForm.name,
      session_time: attendanceForm.session_time,
      description: attendanceForm.description
    })
    if (res.code === 200) {
      ElMessage.success('考勤创建成功')
      attendanceDialogVisible.value = false
      loadAttendanceData()
    }
  } catch (error) {
    ElMessage.error('创建失败')
  }
}

async function deleteSession(session) {
  ElMessageBox.confirm(`确定删除"${session.name}"吗？`, '提示', {
    type: 'warning'
  }).then(async () => {
    try {
      const res = await deleteAttendanceSession(session.id)
      if (res.code === 200) {
        ElMessage.success('删除成功')
        loadAttendanceData()
      }
    } catch (error) {
      ElMessage.error('删除失败')
    }
  })
}

function recomputeAttendanceRate(row) {
  const recs = Object.values(row.records || {})
  if (!recs.length) {
    row.attendance_rate = 0
    return
  }
  const present = recs.filter(s => s === 'present').length
  const late = recs.filter(s => s === 'late').length
  const score = present + late * 0.5
  row.attendance_rate = Math.round((score / recs.length) * 1000) / 10
}

async function toggleAttendanceStatus(row, sessionId) {
  const currentStatus = row.records[sessionId] || 'absent'
  const statusOrder = ['absent', 'present', 'late', 'leave']
  const currentIndex = statusOrder.indexOf(currentStatus)
  const newStatus = statusOrder[(currentIndex + 1) % statusOrder.length]
  
  row.records[sessionId] = newStatus
  recomputeAttendanceRate(row)
  
  // 保存到后端
  try {
    await updateAttendanceRecords(sessionId, [{
      student_id: row.student_id,
      status: newStatus
    }])
  } catch (error) {
    console.error('更新考勤失败', error)
    ElMessage.error('考勤状态更新失败，请重试')
  }
}

function getAttendanceStatusIcon(status) {
  const icons = {
    present: 'CircleCheck',
    absent: 'CircleClose',
    late: 'Clock',
    leave: 'Warning'
  }
  return icons[status] || 'CircleClose'
}

function getAttendanceStatusColor(status) {
  const colors = {
    present: '#67C23A',
    absent: '#F56C6C',
    late: '#E6A23C',
    leave: '#909399'
  }
  return colors[status] || '#F56C6C'
}

function getAttendanceRateClass(rate) {
  if (rate >= 90) return 'rate-excellent'
  if (rate >= 60) return 'rate-pass'
  return 'rate-fail'
}

// 监听Tab切换，加载考勤数据
watch(activeTab, (newVal) => {
  if (newVal === 'attendance') {
    loadAttendanceData()
  }
})

onMounted(() => {
  loadData()
})
</script>

<style lang="scss" scoped>
.grade-entry-container {
  min-height: calc(100vh - 80px);
  max-width: 1400px;
  margin: 0 auto;
  width: 100%;
  padding: 0;
  box-sizing: border-box;
  overflow-x: hidden;
  
  @media (max-width: 1400px) {
    max-width: 100%;
    padding: 0 10px;
  }
  
  @media (max-width: 768px) {
    padding: 0 5px;
  }
}

.header-card {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
  padding: 20px 24px 0;
  margin-bottom: 24px;
  
  .header-content {
    display: flex;
    justify-content: space-between;
    align-items: flex-start;
    margin-bottom: 24px;
    
    .header-left {
      display: flex;
      gap: 16px;
      
      .back-btn {
        margin-top: 4px;
      }
      
      .title-section {
        .page-title {
          font-size: 20px;
          font-weight: 600;
          color: #303133;
          margin: 0 0 8px 0;
        }
        
        .course-meta {
          display: flex;
          align-items: center;
          gap: 12px;
          
          .course-name {
            font-size: 14px;
            color: #606266;
          }
        }
      }
    }
    
    .header-right {
      display: flex;
      align-items: center;
      gap: 16px;
      
      .display-mode {
        display: flex;
        align-items: center;
        gap: 8px;
        
        .label {
          font-size: 14px;
          color: #606266;
        }
      }
      
      .action-btns {
        display: flex;
        gap: 12px;
      }
    }
  }
  
  .assessment-nav {
    border-top: 1px solid #ebeef5;
    margin: 0 -24px;
    padding: 0 24px;
    
    .nav-scroll {
      display: flex;
      overflow-x: auto;
      gap: 8px;
      padding: 12px 0;
      
      .nav-item {
        min-width: 160px;
        padding: 12px 16px;
        border-radius: 8px;
        cursor: pointer;
        transition: all 0.2s;
        border: 1px solid transparent;
        
        &:hover {
          background: #f5f7fa;
        }
        
        &.active {
          background: #ecf5ff;
          border-color: #409EFF;
          
          .item-name {
            color: #409EFF;
          }
        }
        
        .item-name {
          font-weight: 600;
          color: #303133;
          margin-bottom: 4px;
        }
        
        .item-meta {
          font-size: 12px;
          color: #909399;
          display: flex;
          gap: 8px;
        }
        
        &.total-item {
          border-left: 1px solid #ebeef5;
          margin-left: 8px;
          
          &.active {
            border-left-color: #409EFF;
          }
          
          .item-name {
            color: #E6A23C;
          }
        }
      }
    }
  }
}

.main-content {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
  padding: 24px;
  
  .content-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
    
    .info-block {
      flex: 1;
      margin-right: 24px;
    }
    
    .stat-block {
      font-size: 14px;
      color: #606266;
      background: #f5f7fa;
      padding: 8px 16px;
      border-radius: 4px;
      
      .highlight {
        color: #409EFF;
        font-weight: 600;
        margin-left: 4px;
      }
    }
  }
}

.table-card {
  .student-name-col {
    display: flex;
    align-items: center;
    gap: 8px;
    
    .student-avatar {
      font-size: 12px;
      font-weight: 600;
    }
  }
  
  .score-input-wrapper {
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 8px;
    
    .grade-mode-tag {
      font-size: 15px;
      padding: 0 14px;
      height: 32px;
      line-height: 32px;
    }
    
    .grade-mode-raw-score {
      font-size: 12px;
      color: #909399;
      white-space: nowrap;
    }
    
    .modified-dot {
      width: 6px;
      height: 6px;
      border-radius: 50%;
      background: #E6A23C;
    }
  }
  
  .empty-text {
    color: #c0c4cc;
    font-size: 12px;
  }
  
  .col-header {
    display: flex;
    flex-direction: column;
    align-items: center;
    line-height: 1.4;
    
    .sub-text {
      font-weight: normal;
      font-size: 12px;
      color: #909399;
    }
  }
  
  .score-cell {
    text-align: center;
  }
  
  .total-score-wrapper {
    display: flex;
    justify-content: center;
    
    .score-value {
      font-size: 16px;
      font-weight: 600;
      color: #303133;
    }
  }
  
  .text-danger {
    color: #F56C6C;
    font-weight: 600;
  }
  
  .text-success {
    color: #67C23A;
    font-weight: 600;
  }
  
  .rank-badge {
    width: 24px;
    height: 24px;
    border-radius: 50%;
    color: #fff;
    display: flex;
    align-items: center;
    justify-content: center;
    margin: 0 auto;
    font-size: 12px;
    font-weight: 600;
    
    &.rank-1 { background: #FFD700; }
    &.rank-2 { background: #C0C0C0; }
    &.rank-3 { background: #CD7F32; }
  }
}

// 考勤相关样式
.attendance-item {
  &.active {
    .item-name {
      color: #67C23A !important;
    }
  }
  
  .item-name {
    color: #67C23A;
  }
}

.session-header {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 4px;
}

.attendance-icon {
  cursor: pointer;
  font-size: 20px;
  transition: transform 0.2s;
  
  &:hover {
    transform: scale(1.2);
  }
}

.rate-excellent {
  color: #67C23A;
  font-weight: 600;
}

.rate-pass {
  color: #E6A23C;
  font-weight: 600;
}

.rate-fail {
  color: #F56C6C;
  font-weight: 600;
}
</style>
