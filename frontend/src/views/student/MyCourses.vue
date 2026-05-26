<template>
  <div class="my-courses-container">
    <div class="page-header">
      <h1 class="page-title">我的课程</h1>
      <p class="page-desc">查看您已选修的所有课程</p>
    </div>
    
    <div class="course-grid" v-loading="loading">
      <div
        v-for="course in courses"
        :key="course.id"
        class="course-card"
        @click="viewCourse(course)"
      >
        <div class="course-header" :style="{ background: getGradient(course.id) }">
          <div class="course-icon">
            <el-icon :size="32"><Reading /></el-icon>
          </div>
        </div>
        
        <div class="course-body">
          <h3 class="course-name">{{ course.name }}</h3>
          <p class="course-code">{{ course.code || '暂无课程代码' }}</p>
          
          <div class="course-info">
            <div class="info-item">
              <el-icon><User /></el-icon>
              <span>{{ course.teacher_name }}</span>
            </div>
            <div class="info-item">
              <el-icon><Calendar /></el-icon>
              <span>{{ course.semester || '未设置' }}</span>
            </div>
          </div>
        </div>
        
        <div class="course-footer">
          <el-button size="small" type="primary" @click.stop="viewGrades(course)">
            查看成绩
          </el-button>
        </div>
      </div>
    </div>
    
    <el-empty v-if="!courses.length && !loading" description="暂未选修任何课程" />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { Reading, User, Calendar } from '@element-plus/icons-vue'
import { getCourses } from '@/api/course'

const router = useRouter()
const courses = ref([])
const loading = ref(false)

const gradients = [
  'linear-gradient(135deg, #409EFF 0%, #66b1ff 100%)',
  'linear-gradient(135deg, #67C23A 0%, #85ce61 100%)',
  'linear-gradient(135deg, #E6A23C 0%, #ebb563 100%)',
  'linear-gradient(135deg, #F56C6C 0%, #f78989 100%)',
  'linear-gradient(135deg, #909399 0%, #a6a9ad 100%)'
]

function getGradient(id) {
  return gradients[id % gradients.length]
}

async function loadCourses() {
  loading.value = true
  try {
    const res = await getCourses({})
    if (res.code === 200) {
      courses.value = res.data.list
    }
  } finally {
    loading.value = false
  }
}

function viewCourse(course) {
  router.push('/my-grades')
}

function viewGrades(course) {
  router.push('/my-grades')
}

onMounted(() => {
  loadCourses()
})
</script>

<style lang="scss" scoped>
.my-courses-container {
  width: 100%;
  max-width: 100%;
  box-sizing: border-box;
  overflow-x: hidden;
  
  .page-header {
    margin-bottom: 24px;
    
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
  }
  
  .course-grid {
    display: grid;
    grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
    gap: 20px;
  }
  
  .course-card {
    background: #fff;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
    transition: all 0.3s;
    cursor: pointer;
    
    &:hover {
      transform: translateY(-4px);
      box-shadow: 0 8px 24px rgba(0, 0, 0, 0.12);
    }
    
    .course-header {
      height: 80px;
      display: flex;
      align-items: center;
      justify-content: center;
      
      .course-icon {
        width: 50px;
        height: 50px;
        background: rgba(255, 255, 255, 0.2);
        border-radius: 12px;
        display: flex;
        align-items: center;
        justify-content: center;
        color: #fff;
      }
    }
    
    .course-body {
      padding: 20px;
      
      .course-name {
        font-size: 16px;
        font-weight: 600;
        color: #303133;
        margin-bottom: 4px;
      }
      
      .course-code {
        font-size: 12px;
        color: #909399;
        margin-bottom: 16px;
      }
      
      .course-info {
        .info-item {
          display: flex;
          align-items: center;
          gap: 8px;
          font-size: 13px;
          color: #606266;
          margin-bottom: 8px;
        }
      }
    }
    
    .course-footer {
      padding: 12px 20px;
      border-top: 1px solid #f0f2f5;
    }
  }
}
</style>
