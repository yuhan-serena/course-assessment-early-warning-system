<template>
  <el-container class="layout-container">
    <!-- 侧边栏 -->
    <el-aside :width="isCollapse ? '64px' : '220px'" class="layout-aside">
      <div class="logo-section">
        <div class="logo-icon">
          <el-icon :size="24"><DataAnalysis /></el-icon>
        </div>
        <span v-show="!isCollapse" class="logo-text">学情分析系统</span>
      </div>
      
      <el-menu
        :default-active="activeMenu"
        :collapse="isCollapse"
        :collapse-transition="false"
        class="aside-menu"
        background-color="#1e293b"
        text-color="#94a3b8"
        active-text-color="#ffffff"
        router
      >
        <el-menu-item index="/dashboard">
          <el-icon><HomeFilled /></el-icon>
          <template #title>工作台</template>
        </el-menu-item>
        
        <!-- 教师菜单 -->
        <template v-if="userStore.isTeacher">
          <el-menu-item index="/courses">
            <el-icon><Collection /></el-icon>
            <template #title>课程管理</template>
          </el-menu-item>
          
          <el-menu-item index="/warnings">
            <el-icon><Bell /></el-icon>
            <template #title>预警管理</template>
          </el-menu-item>
          
          <el-menu-item index="/templates">
            <el-icon><Document /></el-icon>
            <template #title>考核模板</template>
          </el-menu-item>
        </template>
        
        <!-- 学生菜单 -->
        <template v-if="userStore.isStudent">
          <el-menu-item index="/my-courses">
            <el-icon><Reading /></el-icon>
            <template #title>我的课程</template>
          </el-menu-item>
          
          <el-menu-item index="/my-grades">
            <el-icon><Ticket /></el-icon>
            <template #title>我的成绩</template>
          </el-menu-item>
          
          <el-menu-item index="/my-report">
            <el-icon><TrendCharts /></el-icon>
            <template #title>学情报告</template>
          </el-menu-item>
        </template>
        
        <el-menu-item index="/messages">
          <el-icon><Message /></el-icon>
          <template #title>消息通知</template>
        </el-menu-item>
      </el-menu>
    </el-aside>
    
    <el-container class="main-container">
      <!-- 顶部导航 -->
      <el-header class="layout-header">
        <div class="header-left">
          <el-icon 
            class="collapse-btn" 
            :size="20"
            @click="toggleCollapse"
          >
            <Fold v-if="!isCollapse" />
            <Expand v-else />
          </el-icon>
          
          <el-breadcrumb separator="/">
            <el-breadcrumb-item :to="{ path: '/dashboard' }">首页</el-breadcrumb-item>
            <el-breadcrumb-item v-if="currentRoute.meta.title">
              {{ currentRoute.meta.title }}
            </el-breadcrumb-item>
          </el-breadcrumb>
        </div>
        
        <div class="header-right">
          <el-dropdown trigger="click" @command="handleCommand">
            <div class="user-info">
              <el-avatar :size="36" class="user-avatar">
                {{ userStore.user?.name?.charAt(0) }}
              </el-avatar>
              <div class="user-detail">
                <span class="user-name">{{ userStore.user?.name }}</span>
                <span class="user-role">{{ roleText }}</span>
              </div>
              <el-icon><ArrowDown /></el-icon>
            </div>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item command="profile">
                  <el-icon><User /></el-icon>个人信息
                </el-dropdown-item>
                <el-dropdown-item command="password">
                  <el-icon><Lock /></el-icon>修改密码
                </el-dropdown-item>
                <el-dropdown-item divided command="logout">
                  <el-icon><SwitchButton /></el-icon>退出登录
                </el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      
      <!-- 主内容区 -->
      <el-main class="layout-main">
        <router-view v-slot="{ Component }">
          <transition name="fade" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
  
  <!-- 个人信息弹窗 -->
  <el-dialog
    v-model="profileDialogVisible"
    title="个人信息"
    width="500px"
    :close-on-click-modal="false"
  >
    <el-form
      ref="profileFormRef"
      :model="profileForm"
      :rules="profileRules"
      label-width="80px"
    >
      <el-form-item label="用户名">
        <el-input :value="userStore.user?.username" disabled />
      </el-form-item>
      <el-form-item label="姓名" prop="name">
        <el-input v-model="profileForm.name" placeholder="请输入姓名" />
      </el-form-item>
      <el-form-item label="年级" prop="grade" v-if="userStore.user?.role === 'student'">
        <el-input v-model="profileForm.grade" placeholder="如：2022级" />
      </el-form-item>
      <el-form-item label="班级" prop="class_name" v-if="userStore.user?.role === 'student'">
        <el-input v-model="profileForm.class_name" placeholder="如：计算机1班" />
      </el-form-item>
      <el-form-item label="邮箱" prop="email">
        <el-input v-model="profileForm.email" placeholder="请输入邮箱" />
      </el-form-item>
      <el-form-item label="手机号" prop="phone">
        <el-input v-model="profileForm.phone" placeholder="请输入手机号" />
      </el-form-item>
      <el-form-item label="角色">
        <el-input :value="roleText" disabled />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="profileDialogVisible = false">取消</el-button>
      <el-button type="primary" @click="submitProfile">保存</el-button>
    </template>
  </el-dialog>
  
  <!-- 修改密码弹窗 -->
  <el-dialog
    v-model="passwordDialogVisible"
    title="修改密码"
    width="500px"
    :close-on-click-modal="false"
  >
    <el-form
      ref="passwordFormRef"
      :model="passwordForm"
      :rules="passwordRules"
      label-width="100px"
    >
      <el-form-item label="原密码" prop="oldPassword">
        <el-input
          v-model="passwordForm.oldPassword"
          type="password"
          placeholder="请输入原密码"
          show-password
        />
      </el-form-item>
      <el-form-item label="新密码" prop="newPassword">
        <el-input
          v-model="passwordForm.newPassword"
          type="password"
          placeholder="请输入新密码（至少6位）"
          show-password
        />
      </el-form-item>
      <el-form-item label="确认密码" prop="confirmPassword">
        <el-input
          v-model="passwordForm.confirmPassword"
          type="password"
          placeholder="请再次输入新密码"
          show-password
        />
      </el-form-item>
    </el-form>
    <template #footer>
      <el-button @click="passwordDialogVisible = false">取消</el-button>
      <el-button type="primary" @click="submitPassword">确定</el-button>
    </template>
  </el-dialog>
</template>

<script setup>
import { ref, computed, reactive } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { ElMessageBox, ElMessage } from 'element-plus'
import { useUserStore } from '@/stores/user'
import { getUserInfo, updateProfile, changePassword } from '@/api/auth'
import {
  DataAnalysis, HomeFilled, Collection, Bell, Document,
  Reading, Ticket, TrendCharts, Message, Fold, Expand,
  ArrowDown, User, Lock, SwitchButton
} from '@element-plus/icons-vue'

const route = useRoute()
const router = useRouter()
const userStore = useUserStore()

const isCollapse = ref(false)
const currentRoute = computed(() => route)
const activeMenu = computed(() => route.path)

const roleText = computed(() => {
  const roles = { teacher: '教师', student: '学生', admin: '管理员' }
  return roles[userStore.user?.role] || ''
})

// 个人信息弹窗
const profileDialogVisible = ref(false)
const profileFormRef = ref(null)
const profileForm = reactive({
  name: '',
  email: '',
  phone: '',
  grade: '',
  class_name: ''
})

const profileRules = {
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  email: [
    { type: 'email', message: '请输入正确的邮箱地址', trigger: 'blur' }
  ],
  phone: [
    { pattern: /^1[3-9]\d{9}$/, message: '请输入正确的手机号', trigger: 'blur' }
  ]
}

// 修改密码弹窗
const passwordDialogVisible = ref(false)
const passwordFormRef = ref(null)
const passwordForm = reactive({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const passwordRules = {
  oldPassword: [{ required: true, message: '请输入原密码', trigger: 'blur' }],
  newPassword: [
    { required: true, message: '请输入新密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能少于6位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请确认新密码', trigger: 'blur' },
    {
      validator: (rule, value, callback) => {
        if (value !== passwordForm.newPassword) {
          callback(new Error('两次输入的密码不一致'))
        } else {
          callback()
        }
      },
      trigger: 'blur'
    }
  ]
}

function toggleCollapse() {
  isCollapse.value = !isCollapse.value
}

async function handleCommand(command) {
  switch (command) {
    case 'profile':
      await loadProfile()
      profileDialogVisible.value = true
      break
    case 'password':
      resetPasswordForm()
      passwordDialogVisible.value = true
      break
    case 'logout':
      ElMessageBox.confirm('确定要退出登录吗？', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }).then(() => {
        userStore.logout()
      })
      break
  }
}

// 加载个人信息
async function loadProfile() {
  try {
    const res = await getUserInfo()
    if (res.code === 200) {
      profileForm.name = res.data.name || ''
      profileForm.email = res.data.email || ''
      profileForm.phone = res.data.phone || ''
      profileForm.grade = res.data.grade || ''
      profileForm.class_name = res.data.class_name || ''
    }
  } catch (error) {
    ElMessage.error('加载个人信息失败')
  }
}

// 提交个人信息
async function submitProfile() {
  if (!profileFormRef.value) return
  
  await profileFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        const res = await updateProfile({
          name: profileForm.name,
          email: profileForm.email || null,
          phone: profileForm.phone || null,
          grade: profileForm.grade || null,
          class_name: profileForm.class_name || null
        })
        if (res.code === 200) {
          ElMessage.success('更新成功')
          // 更新 store 中的用户信息
          if (userStore.user) {
            userStore.user.name = res.data.name
            userStore.user.email = res.data.email
            userStore.user.phone = res.data.phone
            userStore.user.grade = res.data.grade
            userStore.user.class_name = res.data.class_name
            // 同步更新 localStorage
            localStorage.setItem('user', JSON.stringify(userStore.user))
          }
          profileDialogVisible.value = false
        }
      } catch (error) {
        ElMessage.error('更新失败')
      }
    }
  })
}

// 重置密码表单
function resetPasswordForm() {
  passwordForm.oldPassword = ''
  passwordForm.newPassword = ''
  passwordForm.confirmPassword = ''
  if (passwordFormRef.value) {
    passwordFormRef.value.clearValidate()
  }
}

// 提交修改密码
async function submitPassword() {
  if (!passwordFormRef.value) return
  
  await passwordFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        const res = await changePassword(passwordForm.oldPassword, passwordForm.newPassword)
        if (res.code === 200) {
          ElMessage.success('密码修改成功')
          passwordDialogVisible.value = false
          resetPasswordForm()
        }
      } catch (error) {
        ElMessage.error(error.response?.data?.detail || '密码修改失败')
      }
    }
  })
}
</script>

<style lang="scss" scoped>
.layout-container {
  height: 100vh;
  background-color: #f0f2f5;
}

.layout-aside {
  background: linear-gradient(180deg, #1e293b 0%, #0f172a 100%);
  transition: width 0.3s ease;
  box-shadow: 2px 0 8px rgba(0, 0, 0, 0.15);
  
  .logo-section {
    height: 60px;
    display: flex;
    align-items: center;
    justify-content: center;
    padding: 0 16px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.1);
    
    .logo-icon {
      width: 40px;
      height: 40px;
      background: linear-gradient(135deg, #409EFF, #66b1ff);
      border-radius: 10px;
      display: flex;
      align-items: center;
      justify-content: center;
      color: #fff;
      flex-shrink: 0;
    }
    
    .logo-text {
      margin-left: 12px;
      font-size: 16px;
      font-weight: 600;
      color: #fff;
      white-space: nowrap;
    }
  }
  
  .aside-menu {
    border-right: none;
    
    :deep(.el-menu-item) {
      margin: 4px 8px;
      border-radius: 8px;
      
      &:hover {
        background-color: rgba(64, 158, 255, 0.15) !important;
      }
      
      &.is-active {
        background: linear-gradient(135deg, #409EFF, #66b1ff) !important;
        color: #fff !important;
        box-shadow: 0 4px 12px rgba(64, 158, 255, 0.4);
      }
    }
  }
}

.main-container {
  display: flex;
  flex-direction: column;
}

.layout-header {
  height: 60px;
  background: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  box-shadow: 0 1px 4px rgba(0, 0, 0, 0.08);
  
  .header-left {
    display: flex;
    align-items: center;
    gap: 16px;
    
    .collapse-btn {
      cursor: pointer;
      padding: 8px;
      border-radius: 8px;
      transition: all 0.3s;
      
      &:hover {
        background: #f5f7fa;
        color: #409EFF;
      }
    }
  }
  
  .header-right {
    .user-info {
      display: flex;
      align-items: center;
      gap: 12px;
      cursor: pointer;
      padding: 8px 12px;
      border-radius: 8px;
      transition: all 0.3s;
      
      &:hover {
        background: #f5f7fa;
      }
      
      .user-avatar {
        background: linear-gradient(135deg, #409EFF, #66b1ff);
        color: #fff;
        font-weight: 600;
      }
      
      .user-detail {
        display: flex;
        flex-direction: column;
        
        .user-name {
          font-size: 14px;
          font-weight: 500;
          color: #303133;
        }
        
        .user-role {
          font-size: 12px;
          color: #909399;
        }
      }
    }
  }
}

.layout-main {
  padding: 20px;
  overflow-y: auto;
  background: #f0f2f5;
  box-sizing: border-box;
  min-height: calc(100vh - 60px);
  
  // 确保子元素不会溢出
  > * {
    max-width: 100%;
    box-sizing: border-box;
  }
  
  // 修复可能的布局问题
  .el-row {
    margin-left: -10px;
    margin-right: -10px;
    
    .el-col {
      padding-left: 10px;
      padding-right: 10px;
    }
  }
}

// 页面切换动画
.fade-enter-active,
.fade-leave-active {
  transition: opacity 0.2s ease;
}

.fade-enter-from,
.fade-leave-to {
  opacity: 0;
}
</style>
