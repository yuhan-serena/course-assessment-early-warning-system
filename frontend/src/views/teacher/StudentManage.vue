<template>
  <div class="student-manage-container">
    <!-- 头部卡片 -->
    <div class="page-header-card">
      <div class="header-content">
        <div class="header-left">
          <el-button @click="goBack" circle :icon="ArrowLeft" class="back-btn" />
          <div class="title-section">
            <h1 class="page-title">学生管理</h1>
            <span class="course-name">{{ courseName }}</span>
          </div>
        </div>
        <div class="header-actions">
          <el-button @click="handleDownloadTemplate" plain>
            <el-icon><Download /></el-icon>下载模板
          </el-button>
          <el-upload
            ref="uploadRef"
            :auto-upload="false"
            :show-file-list="false"
            accept=".xlsx,.xls"
            @change="handleFileChange"
            class="upload-btn"
          >
            <el-button type="primary">
              <el-icon><Upload /></el-icon>批量导入Excel
            </el-button>
          </el-upload>
          <el-button @click="showAddDialog">
            <el-icon><Plus /></el-icon>手动添加
          </el-button>
        </div>
      </div>
    </div>

    <div class="main-content">
      <!-- 导入提示条 -->
      <el-alert
        class="import-hint"
        type="info"
        :closable="false"
        show-icon
      >
        <template #default>
          <span>
            支持批量导入：点击右上角 <strong>「批量导入 Excel」</strong>；首次使用请先 <strong>「下载模板」</strong>，按列填写学号、姓名（必填）和邮箱、手机号（选填）后上传。
          </span>
        </template>
      </el-alert>

      <!-- 搜索和过滤栏 -->
      <div class="filter-card">
        <div class="filter-left">
          <el-input
            v-model="searchKeyword"
            placeholder="搜索学号或姓名..."
            clearable
            class="search-input"
            @keyup.enter="loadStudents"
          >
            <template #prefix>
              <el-icon><Search /></el-icon>
            </template>
          </el-input>
          <el-button type="primary" @click="loadStudents">搜索</el-button>
        </div>
        <div class="filter-right">
          <el-tag effect="plain" type="info" round class="total-tag">
            共 {{ total }} 名学生
          </el-tag>
        </div>
      </div>

      <!-- 学生列表表格 -->
      <div class="table-card">
        <el-table 
          :data="students" 
          stripe 
          v-loading="loading" 
          :header-cell-style="{ background: '#f5f7fa', color: '#606266' }"
          style="width: 100%"
        >
          <el-table-column type="index" label="序号" width="80" align="center" />
          <el-table-column prop="username" label="学号" min-width="120" sortable>
            <template #default="{ row }">
              <span class="student-id">{{ row.username }}</span>
            </template>
          </el-table-column>
          <el-table-column prop="name" label="姓名" min-width="100">
            <template #default="{ row }">
              <div class="student-name-col">
                <el-avatar :size="28" class="student-avatar">{{ row.name?.charAt(0) }}</el-avatar>
                <span class="name-text">{{ row.name }}</span>
              </div>
            </template>
          </el-table-column>
          <el-table-column prop="grade" label="年级" min-width="100">
            <template #default="{ row }">
              {{ row.grade || '-' }}
            </template>
          </el-table-column>
          <el-table-column prop="class_name" label="班级" min-width="120">
            <template #default="{ row }">
              {{ row.class_name || '-' }}
            </template>
          </el-table-column>
          <el-table-column label="操作" width="200" fixed="right" align="center">
            <template #default="{ row }">
              <el-tooltip content="查看学情分析" placement="top">
                <el-button type="primary" size="small" circle @click="viewStudent(row)">
                  <el-icon><TrendCharts /></el-icon>
                </el-button>
              </el-tooltip>
              <el-tooltip content="移出课程" placement="top">
                <el-button type="danger" size="small" circle @click="removeStudent(row)">
                  <el-icon><Delete /></el-icon>
                </el-button>
              </el-tooltip>
            </template>
          </el-table-column>
        </el-table>
        
        <!-- 分页 -->
        <div class="pagination-wrapper">
          <el-pagination
            v-model:current-page="currentPage"
            v-model:page-size="pageSize"
            :page-sizes="[20, 50, 100]"
            :total="total"
            layout="total, sizes, prev, pager, next"
            background
            @size-change="loadStudents"
            @current-change="loadStudents"
          />
        </div>
      </div>
    </div>
    
    <!-- 添加学生对话框 -->
    <el-dialog v-model="addDialogVisible" title="添加学生" width="600px" destroy-on-close>
      <div class="dialog-content">
        <el-input
          v-model="searchStudent"
          placeholder="输入学号或姓名进行搜索..."
          clearable
          size="large"
          @input="handleSearch"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        
        <div class="search-results-container">
          <template v-if="searchResults.length">
            <div
              v-for="student in searchResults"
              :key="student.id"
              class="result-item"
              :class="{ selected: selectedStudents.includes(student.id) }"
              @click="toggleSelect(student)"
            >
              <div class="student-info">
                <el-avatar :size="36" class="result-avatar">{{ student.name?.charAt(0) }}</el-avatar>
                <div class="info-text">
                  <span class="name">{{ student.name }}</span>
                  <span class="username">{{ student.username }}</span>
                </div>
              </div>
              <div class="select-status">
                <el-icon v-if="selectedStudents.includes(student.id)" color="#67C23A" :size="20">
                  <CircleCheckFilled />
                </el-icon>
                <div v-else class="unchecked-circle"></div>
              </div>
            </div>
          </template>
           <el-empty v-else-if="searchStudent" description="未找到匹配的学生" :image-size="80" />
           <div v-else class="search-placeholder">
             <el-icon :size="48" color="#dcdfe6"><Search /></el-icon>
             <p>请输入关键词搜索学生</p>
           </div>
        </div>
      </div>
      
      <template #footer>
        <span class="dialog-footer">
          <div class="selected-count" v-if="selectedStudents.length">
            已选择 <span class="count">{{ selectedStudents.length }}</span> 名学生
          </div>
          <div class="footer-btns">
            <el-button @click="addDialogVisible = false">取消</el-button>
            <el-button type="primary" :disabled="!selectedStudents.length" @click="confirmAdd">
              确认添加
            </el-button>
          </div>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import {
  Download, Upload, Plus, Search, CircleCheckFilled, ArrowLeft, Delete, TrendCharts
} from '@element-plus/icons-vue'
import { getCourseDetail, getCourseStudents } from '@/api/course'
import { addStudentsToCourse, removeStudentFromCourse, importStudents, downloadTemplate, searchStudents } from '@/api/student'

const route = useRoute()
const router = useRouter()
const courseId = route.params.id

const courseName = ref('')
const students = ref([])
const total = ref(0)
const loading = ref(false)
const searchKeyword = ref('')
const currentPage = ref(1)
const pageSize = ref(50)

// 添加学生
const addDialogVisible = ref(false)
const searchStudent = ref('')
const searchResults = ref([])
const selectedStudents = ref([])

function goBack() {
  router.push('/courses')
}

async function loadCourse() {
  const res = await getCourseDetail(courseId)
  if (res.code === 200) {
    courseName.value = res.data.name
  }
}

async function loadStudents() {
  loading.value = true
  try {
    const res = await getCourseStudents(courseId, {
      page: currentPage.value,
      page_size: pageSize.value,
      keyword: searchKeyword.value
    })
    if (res.code === 200) {
      students.value = res.data.list
      total.value = res.data.total
    }
  } catch (error) {
    console.error('加载学生列表失败', error)
  } finally {
    loading.value = false
  }
}

async function handleSearch() {
  if (!searchStudent.value) {
    searchResults.value = []
    return
  }
  
  try {
    const res = await searchStudents(searchStudent.value)
    if (res.code === 200) {
      searchResults.value = res.data
    }
  } catch (error) {
    console.error('搜索失败', error)
  }
}

function toggleSelect(student) {
  const index = selectedStudents.value.indexOf(student.id)
  if (index > -1) {
    selectedStudents.value.splice(index, 1)
  } else {
    selectedStudents.value.push(student.id)
  }
}

async function confirmAdd() {
  try {
    const res = await addStudentsToCourse(courseId, selectedStudents.value)
    if (res.code === 200) {
      ElMessage.success(res.message)
      addDialogVisible.value = false
      selectedStudents.value = []
      searchStudent.value = ''
      searchResults.value = []
      loadStudents()
    }
  } catch (error) {
    ElMessage.error('添加失败')
  }
}

function showAddDialog() {
  selectedStudents.value = []
  searchStudent.value = ''
  searchResults.value = []
  addDialogVisible.value = true
}

async function removeStudent(student) {
  ElMessageBox.confirm(`确定将学生"${student.name}"移出课程吗？`, '提示', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await removeStudentFromCourse(courseId, student.id)
      ElMessage.success('已移出课程')
      loadStudents()
    } catch (error) {
      ElMessage.error('操作失败')
    }
  })
}

function viewStudent(student) {
  router.push(`/courses/${courseId}/student/${student.id}`)
}

async function handleFileChange(file) {
  if (!file.raw) return
  
  try {
    const res = await importStudents(courseId, file.raw)
    if (res.code === 200) {
      ElMessage.success(res.message)
      if (res.data?.errors?.length) {
        // 把错误列表写到消息框
        ElMessageBox.alert(res.data.errors.join('\n'), '部分行导入失败', {
          confirmButtonText: '我知道了',
          type: 'warning',
        })
      }
      loadStudents()
    }
  } catch (error) {
    const detail = error?.response?.data?.detail
    ElMessage.error(detail || '导入失败，请检查 Excel 列是否包含「学号」「姓名」')
  }
}

async function handleDownloadTemplate() {
  try {
    const res = await downloadTemplate()
    const blob = new Blob([res], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' })
    const url = window.URL.createObjectURL(blob)
    const link = document.createElement('a')
    link.href = url
    link.download = '学生导入模板.xlsx'
    link.click()
    window.URL.revokeObjectURL(url)
  } catch (error) {
    ElMessage.error('下载失败')
  }
}

onMounted(() => {
  loadCourse()
  loadStudents()
})
</script>

<style lang="scss" scoped>
.student-manage-container {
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

.page-header-card {
  background: #fff;
  border-radius: 12px;
  padding: 24px;
  margin-bottom: 24px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);

  .header-content {
    display: flex;
    justify-content: space-between;
    align-items: center;
    
    .header-left {
      display: flex;
      align-items: center;
      gap: 16px;
      
      .back-btn {
        font-size: 18px;
        color: #606266;
        &:hover {
          color: #409EFF;
          background-color: #ecf5ff;
        }
      }
      
      .title-section {
        .page-title {
          font-size: 20px;
          font-weight: 600;
          color: #303133;
          margin: 0 0 4px 0;
        }
        
        .course-name {
          font-size: 14px;
          color: #909399;
        }
      }
    }
    
    .header-actions {
      display: flex;
      gap: 12px;
      
      .upload-btn {
        display: inline-block;
      }
    }
  }
}

.main-content {
  background: #fff;
  border-radius: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.04);
  padding: 24px;

  .import-hint {
    margin-bottom: 16px;
    border-radius: 8px;
  }
  
  .filter-card {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 24px;
    
    .filter-left {
      display: flex;
      gap: 12px;
      
      .search-input {
        width: 300px;
        
        :deep(.el-input__wrapper) {
          border-radius: 20px;
        }
      }
      
      .el-button {
        border-radius: 20px;
      }
    }
    
    .total-tag {
      font-size: 13px;
      padding: 6px 16px;
    }
  }
}

.table-card {
  .student-id {
    font-family: monospace;
    font-weight: 500;
  }
  
  .student-name-col {
    display: flex;
    align-items: center;
    gap: 12px;
    
    .student-avatar {
      background: #409EFF;
      color: #fff;
      font-size: 14px;
    }
    
    .name-text {
      font-weight: 500;
    }
  }
  
  .pagination-wrapper {
    margin-top: 24px;
    display: flex;
    justify-content: center;
  }
}

.dialog-content {
  .search-results-container {
    margin-top: 20px;
    height: 400px;
    overflow-y: auto;
    border: 1px solid #ebeef5;
    border-radius: 8px;
    padding: 12px;
    
    .result-item {
      display: flex;
      justify-content: space-between;
      align-items: center;
      padding: 12px 16px;
      border-radius: 8px;
      cursor: pointer;
      transition: all 0.2s;
      margin-bottom: 8px;
      border: 1px solid transparent;
      
      &:hover {
        background: #f5f7fa;
      }
      
      &.selected {
        background: #ecf5ff;
        border-color: #c6e2ff;
      }
      
      .student-info {
        display: flex;
        align-items: center;
        gap: 12px;
        
        .result-avatar {
          background: #67C23A;
          color: #fff;
        }
        
        .info-text {
          display: flex;
          flex-direction: column;
          
          .name {
            font-weight: 500;
            color: #303133;
            font-size: 15px;
          }
          
          .username {
            font-size: 13px;
            color: #909399;
          }
        }
      }
      
      .select-status {
        .unchecked-circle {
          width: 20px;
          height: 20px;
          border: 2px solid #dcdfe6;
          border-radius: 50%;
        }
      }
    }
    
    .search-placeholder {
      height: 100%;
      display: flex;
      flex-direction: column;
      align-items: center;
      justify-content: center;
      color: #909399;
      
      p {
        margin-top: 12px;
        font-size: 14px;
      }
    }
  }
}

.dialog-footer {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
  
  .selected-count {
    font-size: 14px;
    color: #606266;
    
    .count {
      color: #409EFF;
      font-weight: 600;
      font-size: 16px;
    }
  }
  
  .footer-btns {
    margin-left: auto;
  }
}
</style>
