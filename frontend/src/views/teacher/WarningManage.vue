<template>
  <div class="warning-manage-container">
    <el-tabs v-model="activeTab">
      <!-- 预警记录 -->
      <el-tab-pane label="预警记录" name="records">
        <div class="card">
          <div class="filter-bar">
            <el-select v-model="selectedCourse" placeholder="选择课程" clearable style="width: 200px" @change="loadWarningRecords">
              <el-option
                v-for="course in courses"
                :key="course.id"
                :label="course.name"
                :value="course.id"
              />
            </el-select>
          </div>
          
          <el-table :data="warningRecords" stripe v-loading="loading">
            <el-table-column prop="student_name" label="学生" width="100" />
            <el-table-column prop="student_username" label="学号" width="140" />
            <el-table-column prop="course_name" label="课程" width="150" />
            <el-table-column prop="rule_name" label="预警规则" min-width="150" />
            <el-table-column label="详情" min-width="200">
              <template #default="{ row }">
                <span v-if="row.details">
                  {{ formatDetails(row.details) }}
                </span>
              </template>
            </el-table-column>
            <el-table-column label="状态" width="100">
              <template #default="{ row }">
                <el-tag :type="getStatusTag(row.status)" size="small">
                  {{ getStatusText(row.status) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="消息" width="90">
              <template #default="{ row }">
                <el-tag v-if="row.has_message" type="success" size="small">已通知</el-tag>
                <el-tag v-else type="danger" size="small">未通知</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="created_at" label="预警时间" width="160" />
            <el-table-column label="操作" width="200" fixed="right">
              <template #default="{ row }">
                <el-button type="primary" link @click="showDetailDialog(row)">查看</el-button>
                <el-button v-if="row.status === 'pending'" type="success" link @click="openHandleDialog(row)">处理</el-button>
                <el-button v-if="!row.has_message" type="warning" link @click="resendMessage(row)">补发</el-button>
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-tab-pane>
      
      <!-- 预警规则 -->
      <el-tab-pane label="预警规则" name="rules">
        <div class="card">
          <div class="card-header">
            <span class="title">预警规则管理</span>
            <el-button type="primary" @click="showAddRuleDialog">
              <el-icon><Plus /></el-icon>添加规则
            </el-button>
          </div>
          
          <el-collapse v-model="activeCollapse">
            <el-collapse-item
              v-for="course in courses"
              :key="course.id"
              :title="course.name"
              :name="course.id"
            >
              <el-table :data="getRulesForCourse(course.id)" stripe size="small">
                <el-table-column prop="name" label="规则名称" />
                <el-table-column prop="rule_type" label="规则类型" width="120">
                  <template #default="{ row }">
                    {{ getRuleTypeText(row.rule_type) }}
                  </template>
                </el-table-column>
                <el-table-column prop="threshold" label="阈值" width="100" />
                <el-table-column prop="is_active" label="状态" width="100">
                  <template #default="{ row }">
                    <el-switch
                      :model-value="row.is_active === 'active'"
                      @change="toggleRuleStatus(row)"
                    />
                  </template>
                </el-table-column>
                <el-table-column label="操作" width="150">
                  <template #default="{ row }">
                    <el-button type="primary" link @click="checkWarnings(course.id)">执行检测</el-button>
                    <el-button type="danger" link @click="deleteRule(row)">删除</el-button>
                  </template>
                </el-table-column>
              </el-table>
            </el-collapse-item>
          </el-collapse>
        </div>
      </el-tab-pane>
      
      <!-- 成绩预测 -->
      <el-tab-pane label="成绩预测" name="predict">
        <div class="card">
          <div class="card-header">
            <span class="title">成绩预测与预警</span>
            <el-select v-model="predictCourse" placeholder="选择课程" style="width: 200px">
              <el-option
                v-for="course in courses"
                :key="course.id"
                :label="course.name"
                :value="course.id"
              />
            </el-select>
            <el-button type="primary" @click="runPrediction" :loading="predicting">
              执行预测
            </el-button>
          </div>
          
          <div class="prediction-summary" v-if="predictions.length">
            <div class="summary-item danger">
              <span class="count">{{ highRiskCount }}</span>
              <span class="label">高风险</span>
            </div>
            <div class="summary-item warning">
              <span class="count">{{ mediumRiskCount }}</span>
              <span class="label">中风险</span>
            </div>
            <div class="summary-item success">
              <span class="count">{{ predictions.length - highRiskCount - mediumRiskCount }}</span>
              <span class="label">低风险</span>
            </div>
          </div>
          
          <el-table :data="predictions" stripe>
            <el-table-column prop="student_name" label="学生" width="100" />
            <el-table-column prop="current_score" label="当前成绩" width="100" />
            <el-table-column prop="predicted_score" label="预测总评" width="100" />
            <el-table-column label="预测区间" width="150">
              <template #default="{ row }">
                {{ row.predicted_range[0] }} ~ {{ row.predicted_range[1] }}
              </template>
            </el-table-column>
            <el-table-column prop="risk_level" label="风险等级" width="100">
              <template #default="{ row }">
                <el-tag :type="getRiskTagType(row.risk_level)">
                  {{ getRiskText(row.risk_level) }}
                </el-tag>
              </template>
            </el-table-column>
            <el-table-column label="建议" min-width="200">
              <template #default="{ row }">
                {{ getRiskSuggestion(row) }}
              </template>
            </el-table-column>
          </el-table>
        </div>
      </el-tab-pane>
    </el-tabs>
    
    <!-- 添加规则对话框 -->
    <el-dialog v-model="ruleDialogVisible" title="添加预警规则" width="500px">
      <el-form :model="ruleForm" label-width="100px">
        <el-form-item label="选择课程" required>
          <el-select v-model="ruleForm.course_id" placeholder="请选择" style="width: 100%">
            <el-option
              v-for="course in courses"
              :key="course.id"
              :label="course.name"
              :value="course.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="规则名称" required>
          <el-input v-model="ruleForm.name" placeholder="如：作业成绩预警" />
        </el-form-item>
        <el-form-item label="规则类型" required>
          <el-select v-model="ruleForm.rule_type" style="width: 100%">
            <el-option label="单次成绩低于阈值" value="score_below" />
            <el-option label="总评成绩低于阈值" value="total_below" />
            <el-option label="连续N次低分" value="consecutive_low" />
          </el-select>
        </el-form-item>
        <el-form-item label="阈值">
          <el-input-number v-model="ruleForm.threshold" :min="0" :max="100" />
        </el-form-item>
        <el-form-item label="预警消息">
          <el-input v-model="ruleForm.message" type="textarea" :rows="2" placeholder="发送给学生的预警消息" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="ruleDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitRule">确定</el-button>
      </template>
    </el-dialog>
    
    <!-- 预警详情对话框 -->
    <el-dialog v-model="detailDialogVisible" title="预警详情" width="600px">
      <el-descriptions :column="2" border v-if="currentRecord">
        <el-descriptions-item label="学生姓名">{{ currentRecord.student_name }}</el-descriptions-item>
        <el-descriptions-item label="学号">{{ currentRecord.student_username }}</el-descriptions-item>
        <el-descriptions-item label="课程">{{ currentRecord.course_name }}</el-descriptions-item>
        <el-descriptions-item label="预警规则">{{ currentRecord.rule_name }}</el-descriptions-item>
        <el-descriptions-item label="预警时间">{{ currentRecord.created_at }}</el-descriptions-item>
        <el-descriptions-item label="预警详情" :span="2">
          <div v-if="currentRecord.details">
            <div v-if="currentRecord.details.score !== undefined">
              <p><strong>成绩：</strong>{{ currentRecord.details.score }}分</p>
              <p><strong>阈值：</strong>{{ currentRecord.details.threshold }}分</p>
            </div>
            <div v-else-if="currentRecord.details.total_score !== undefined">
              <p><strong>总评成绩：</strong>{{ currentRecord.details.total_score }}分</p>
            </div>
            <div v-else-if="currentRecord.details.low_count !== undefined">
              <p><strong>连续低分次数：</strong>{{ currentRecord.details.low_count }}次</p>
              <p><strong>要求次数：</strong>{{ currentRecord.details.required }}次</p>
              <p><strong>阈值：</strong>{{ currentRecord.details.threshold }}分</p>
            </div>
            <pre v-else>{{ JSON.stringify(currentRecord.details, null, 2) }}</pre>
          </div>
          <span v-else>暂无详情</span>
        </el-descriptions-item>
      </el-descriptions>
      <div v-if="currentRecord?.handler_note" class="handler-note">
        <strong>处理备注：</strong>{{ currentRecord.handler_note }}
      </div>
      <template #footer>
        <el-button v-if="currentRecord?.status === 'pending'" type="success" @click="openHandleDialog(currentRecord)">处理预警</el-button>
        <el-button @click="detailDialogVisible = false">关闭</el-button>
      </template>
    </el-dialog>

    <!-- 处理预警对话框 -->
    <el-dialog v-model="handleDialogVisible" title="处理预警" width="540px">
      <el-form :model="handleForm" label-width="100px">
        <el-form-item label="处理结果">
          <el-radio-group v-model="handleForm.status">
            <el-radio label="handled">已处理</el-radio>
            <el-radio label="ignored">已忽略</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="处理备注">
          <el-input v-model="handleForm.handler_note" type="textarea" :rows="3" placeholder="对本次处理的备注（仅内部可见）" />
        </el-form-item>
        <el-form-item>
          <el-checkbox v-model="handleForm.write_evaluation">同时作为本课程评语发给学生</el-checkbox>
        </el-form-item>
        <el-form-item v-if="handleForm.write_evaluation" label="评语">
          <el-input v-model="handleForm.evaluation_content" type="textarea" :rows="4" maxlength="2000" show-word-limit placeholder="该评语将作为本课程的学生评语，并以消息方式通知学生" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="handleDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="handleSubmitting" @click="submitHandle">确认</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { getCourses } from '@/api/course'
import {
  createWarningRule,
  getCourseWarningRules,
  updateWarningRule,
  deleteWarningRule,
  checkWarnings as checkWarningsApi,
  getWarningRecords,
  handleWarningRecord,
  resendWarningMessage,
  predictGrades
} from '@/api/warning'
import { createEvaluation } from '@/api/evaluation'

const activeTab = ref('records')
const courses = ref([])
const loading = ref(false)

// 预警记录
const warningRecords = ref([])
const selectedCourse = ref(null)

// 预警详情对话框
const detailDialogVisible = ref(false)
const currentRecord = ref(null)

// 预警规则
const allRules = ref([])
const activeCollapse = ref([])

// 成绩预测
const predictCourse = ref(null)
const predictions = ref([])
const predicting = ref(false)
const highRiskCount = ref(0)
const mediumRiskCount = ref(0)

// 添加规则
const ruleDialogVisible = ref(false)
const ruleForm = reactive({
  course_id: null,
  name: '',
  rule_type: 'score_below',
  condition: {},
  threshold: 60,
  message: ''
})

// 处理预警
const handleDialogVisible = ref(false)
const handleSubmitting = ref(false)
const handleForm = reactive({
  record_id: null,
  status: 'handled',
  handler_note: '',
  write_evaluation: false,
  evaluation_content: '',
})

function getStatusTag(s) {
  return s === 'pending' ? 'warning' : s === 'handled' ? 'success' : 'info'
}
function getStatusText(s) {
  return s === 'pending' ? '待处理' : s === 'handled' ? '已处理' : '已忽略'
}

function openHandleDialog(row) {
  handleForm.record_id = row.id
  handleForm.status = 'handled'
  handleForm.handler_note = ''
  handleForm.write_evaluation = false
  handleForm.evaluation_content = `针对预警「${row.rule_name}」的反馈：请关注${row.details ? formatDetails(row.details) : ''}`
  // 把 row 也存下来便于后续写评语关联课程
  currentRecord.value = row
  handleDialogVisible.value = true
}

async function submitHandle() {
  if (!handleForm.record_id) return
  handleSubmitting.value = true
  try {
    // 1. 写处理结果（含 handler_note）
    await handleWarningRecord(handleForm.record_id, {
      status: handleForm.status,
      handler_note: handleForm.handler_note,
    })

    // 2. 可选：作为评语同步给学生
    if (handleForm.write_evaluation && handleForm.evaluation_content?.trim()) {
      const row = currentRecord.value
      if (row?.course_id && row?.student_id) {
        await createEvaluation({
          course_id: row.course_id,
          student_id: row.student_id,
          content: handleForm.evaluation_content.trim(),
          related_warning_id: row.id,
          notify_student: true,
        })
      }
    }

    ElMessage.success('预警已处理')
    handleDialogVisible.value = false
    detailDialogVisible.value = false
    loadWarningRecords()
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '处理失败')
  } finally {
    handleSubmitting.value = false
  }
}

async function resendMessage(row) {
  try {
    const res = await resendWarningMessage(row.id)
    if (res.code === 200) {
      ElMessage.success(res.message || '已补发')
      loadWarningRecords()
    }
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || '补发失败')
  }
}

function getRuleTypeText(type) {
  const texts = {
    score_below: '成绩低于',
    total_below: '总评低于',
    consecutive_low: '连续低分'
  }
  return texts[type] || type
}

function getRiskTagType(level) {
  const types = { high: 'danger', medium: 'warning', low: 'success' }
  return types[level] || 'info'
}

function getRiskText(level) {
  const texts = { high: '高风险', medium: '中风险', low: '低风险' }
  return texts[level] || level
}

function getRiskSuggestion(row) {
  if (row.risk_level === 'high') {
    return '建议重点关注，及时与学生沟通'
  } else if (row.risk_level === 'medium') {
    return '建议适当关注学习情况'
  }
  return '保持良好学习状态'
}

function formatDetails(details) {
  if (details.score !== undefined) {
    return `成绩: ${details.score}分, 阈值: ${details.threshold}分`
  }
  if (details.total_score !== undefined) {
    return `总评: ${details.total_score}分`
  }
  return JSON.stringify(details)
}

function getRulesForCourse(courseId) {
  return allRules.value.filter(r => r.course_id === courseId)
}

function showDetailDialog(record) {
  currentRecord.value = record
  detailDialogVisible.value = true
}

async function loadCourses() {
  const res = await getCourses({})
  if (res.code === 200) {
    courses.value = res.data.list
    activeCollapse.value = courses.value.map(c => c.id)
    
    // 加载所有课程的规则
    for (const course of courses.value) {
      const rulesRes = await getCourseWarningRules(course.id)
      if (rulesRes.code === 200) {
        allRules.value.push(...rulesRes.data.map(r => ({ ...r, course_id: course.id })))
      }
    }
  }
}

async function loadWarningRecords() {
  loading.value = true
  try {
    const res = await getWarningRecords({
      course_id: selectedCourse.value
    })
    if (res.code === 200) {
      warningRecords.value = res.data.list
    }
  } finally {
    loading.value = false
  }
}

function showAddRuleDialog() {
  Object.assign(ruleForm, {
    course_id: null,
    name: '',
    rule_type: 'score_below',
    condition: {},
    threshold: 60,
    message: ''
  })
  ruleDialogVisible.value = true
}

async function submitRule() {
  if (!ruleForm.course_id || !ruleForm.name) {
    ElMessage.warning('请填写完整信息')
    return
  }
  
  try {
    await createWarningRule(ruleForm)
    ElMessage.success('规则创建成功')
    ruleDialogVisible.value = false
    // 重新加载规则
    allRules.value = []
    loadCourses()
  } catch (error) {
    ElMessage.error('创建失败')
  }
}

async function toggleRuleStatus(rule) {
  const newStatus = rule.is_active === 'active' ? 'inactive' : 'active'
  try {
    await updateWarningRule(rule.id, { is_active: newStatus })
    rule.is_active = newStatus
  } catch (error) {
    ElMessage.error('操作失败')
  }
}

async function deleteRule(rule) {
  ElMessageBox.confirm('确定删除该预警规则？', '提示', {
    type: 'warning'
  }).then(async () => {
    try {
      await deleteWarningRule(rule.id)
      ElMessage.success('已删除')
      allRules.value = allRules.value.filter(r => r.id !== rule.id)
    } catch (error) {
      ElMessage.error('删除失败')
    }
  })
}

async function checkWarnings(courseId) {
  try {
    const res = await checkWarningsApi(courseId)
    if (res.code === 200) {
      ElMessage.success(res.message)
      loadWarningRecords()
    }
  } catch (error) {
    ElMessage.error('检测失败')
  }
}

async function runPrediction() {
  if (!predictCourse.value) {
    ElMessage.warning('请选择课程')
    return
  }
  
  predicting.value = true
  try {
    const res = await predictGrades(predictCourse.value)
    if (res.code === 200) {
      predictions.value = res.data.predictions
      highRiskCount.value = res.data.high_risk_count
      mediumRiskCount.value = res.data.medium_risk_count
    }
  } catch (error) {
    ElMessage.error('预测失败')
  } finally {
    predicting.value = false
  }
}

onMounted(() => {
  loadCourses()
  loadWarningRecords()
})
</script>

<style lang="scss" scoped>
.warning-manage-container {
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
  overflow-x: hidden;
  
  .filter-bar {
    display: flex;
    gap: 16px;
    margin-bottom: 16px;
  }

  .handler-note {
    margin-top: 12px;
    padding: 10px 12px;
    background: #fdf6ec;
    border-left: 3px solid #E6A23C;
    border-radius: 4px;
    color: #5a4a2a;
    font-size: 13px;
    line-height: 1.5;
    white-space: pre-wrap;
  }
  
  .prediction-summary {
    display: flex;
    gap: 20px;
    margin-bottom: 20px;
    
    .summary-item {
      padding: 16px 24px;
      border-radius: 8px;
      text-align: center;
      
      &.danger {
        background: #fef0f0;
        color: #F56C6C;
      }
      
      &.warning {
        background: #fdf6ec;
        color: #E6A23C;
      }
      
      &.success {
        background: #f0f9eb;
        color: #67C23A;
      }
      
      .count {
        display: block;
        font-size: 24px;
        font-weight: 700;
        margin-bottom: 4px;
      }
      
      .label {
        font-size: 12px;
      }
    }
  }
}
</style>
