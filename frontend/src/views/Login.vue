<template>
  <div class="auth-container">
    <!-- 动态粒子背景 -->
    <canvas ref="particleCanvas" class="particle-canvas"></canvas>
    
    <!-- 主内容区 -->
    <div class="auth-content">
      <!-- 左侧介绍区 -->
      <div class="auth-left">
        <div class="brand-section">
          <div class="logo-wrapper">
            <div class="logo-icon">
              <el-icon :size="48"><DataAnalysis /></el-icon>
            </div>
            <div class="logo-glow"></div>
          </div>
          <h1 class="brand-title">高校课程过程化考核</h1>
          <h2 class="brand-subtitle">与学情分析系统</h2>
        </div>
        
        <div class="features-section">
          <div class="feature-item" v-for="(feature, index) in features" :key="index" 
               :style="{ animationDelay: `${index * 0.15}s` }">
            <div class="feature-icon">
              <el-icon :size="24"><component :is="feature.icon" /></el-icon>
            </div>
            <div class="feature-content">
              <h3>{{ feature.title }}</h3>
              <p>{{ feature.desc }}</p>
            </div>
          </div>
        </div>
        
        <div class="decoration-circles">
          <div class="circle circle-1"></div>
          <div class="circle circle-2"></div>
          <div class="circle circle-3"></div>
        </div>
      </div>
      
      <!-- 右侧表单区 -->
      <div class="auth-right">
        <div class="form-container">
          <!-- 标签切换 -->
          <div class="tab-switch">
            <button 
              :class="['tab-btn', { active: activeTab === 'login' }]"
              @click="activeTab = 'login'"
            >
              登录
            </button>
            <button 
              :class="['tab-btn', { active: activeTab === 'register' }]"
              @click="activeTab = 'register'"
            >
              注册
            </button>
            <div class="tab-indicator" :class="{ 'slide-right': activeTab === 'register' }"></div>
          </div>
          
          <!-- 登录表单 -->
          <Transition name="fade-slide" mode="out-in">
            <div v-if="activeTab === 'login'" key="login" class="form-wrapper">
              <el-form 
                ref="loginFormRef"
                :model="loginForm" 
                :rules="loginRules"
                class="auth-form"
                @submit.prevent="handleLogin"
              >
                <el-form-item prop="username">
                  <el-input
                    v-model="loginForm.username"
                    placeholder="请输入用户名/学号/工号"
                    size="large"
                    :prefix-icon="User"
                    clearable
                  />
                </el-form-item>
                
                <el-form-item prop="password">
                  <el-input
                    v-model="loginForm.password"
                    type="password"
                    placeholder="请输入密码"
                    size="large"
                    :prefix-icon="Lock"
                    show-password
                    @keyup.enter="handleLogin"
                  />
                </el-form-item>
                
                <el-form-item>
                  <el-button
                    type="primary"
                    size="large"
                    class="submit-btn"
                    :loading="loginLoading"
                    @click="handleLogin"
                  >
                    <span v-if="!loginLoading">登 录</span>
                    <span v-else>登录中...</span>
                  </el-button>
                </el-form-item>
              </el-form>
              
              <!-- 测试账号提示 -->
              <div class="test-accounts">
                <p class="tips-title">测试账号</p>
                <div class="account-item" @click="fillTestAccount('teacher')">
                  <el-icon><Avatar /></el-icon>
                  <span>教师：teacher001 / 123456</span>
                </div>
                <div class="account-item" @click="fillTestAccount('student')">
                  <el-icon><UserFilled /></el-icon>
                  <span>学生：2025001001 / 123456</span>
                </div>
              </div>
            </div>
            
            <!-- 注册表单 -->
            <div v-else key="register" class="form-wrapper">
              <el-form 
                ref="registerFormRef"
                :model="registerForm" 
                :rules="registerRules"
                class="auth-form"
                @submit.prevent="handleRegister"
              >
                <el-form-item prop="username">
                  <el-input
                    v-model="registerForm.username"
                    placeholder="请输入用户名/学号/工号"
                    size="large"
                    :prefix-icon="User"
                    clearable
                  />
                </el-form-item>
                
                <el-form-item prop="name">
                  <el-input
                    v-model="registerForm.name"
                    placeholder="请输入真实姓名"
                    size="large"
                    :prefix-icon="Postcard"
                    clearable
                  />
                </el-form-item>
                
                <el-form-item prop="password">
                  <el-input
                    v-model="registerForm.password"
                    type="password"
                    placeholder="请输入密码（至少6位）"
                    size="large"
                    :prefix-icon="Lock"
                    show-password
                  />
                </el-form-item>
                
                <el-form-item prop="confirmPassword">
                  <el-input
                    v-model="registerForm.confirmPassword"
                    type="password"
                    placeholder="请再次输入密码"
                    size="large"
                    :prefix-icon="Lock"
                    show-password
                    @keyup.enter="handleRegister"
                  />
                </el-form-item>
                
                <el-form-item prop="role">
                  <el-select
                    v-model="registerForm.role"
                    placeholder="请选择角色"
                    size="large"
                    style="width: 100%"
                  >
                    <el-option label="学生" value="student">
                      <el-icon style="margin-right: 8px;"><UserFilled /></el-icon>
                      学生
                    </el-option>
                    <el-option label="教师" value="teacher">
                      <el-icon style="margin-right: 8px;"><Avatar /></el-icon>
                      教师
                    </el-option>
                  </el-select>
                </el-form-item>
                
                <el-form-item prop="email">
                  <el-input
                    v-model="registerForm.email"
                    placeholder="请输入邮箱（选填）"
                    size="large"
                    :prefix-icon="Message"
                    clearable
                  />
                </el-form-item>
                
                <el-form-item>
                  <el-button
                    type="primary"
                    size="large"
                    class="submit-btn"
                    :loading="registerLoading"
                    @click="handleRegister"
                  >
                    <span v-if="!registerLoading">注 册</span>
                    <span v-else>注册中...</span>
                  </el-button>
                </el-form-item>
              </el-form>
            </div>
          </Transition>
        </div>
      </div>
    </div>
    
    <!-- 底部版权 -->
    <div class="auth-footer">
      <p>© 2025 高校课程过程化考核与学情分析系统</p>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { 
  User, Lock, DataAnalysis, Message, Postcard,
  Avatar, UserFilled, TrendCharts, Document, Bell
} from '@element-plus/icons-vue'
import { useUserStore } from '@/stores/user'
import { register as registerApi } from '@/api/auth'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

// 表单引用
const loginFormRef = ref(null)
const registerFormRef = ref(null)
const particleCanvas = ref(null)

// 状态
const activeTab = ref('login')
const loginLoading = ref(false)
const registerLoading = ref(false)

// 功能特性
const features = [
  { icon: TrendCharts, title: '数据可视化', desc: '多维度成绩分析与学情展示' },
  { icon: Document, title: '过程化考核', desc: '灵活配置考核项目与权重' },
  { icon: Bell, title: '预警提醒', desc: '智能识别学习风险并预警' }
]

// 登录表单
const loginForm = reactive({
  username: '',
  password: ''
})

const loginRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能小于6位', trigger: 'blur' }
  ]
}

// 注册表单
const registerForm = reactive({
  username: '',
  name: '',
  password: '',
  confirmPassword: '',
  role: 'student',
  email: ''
})

// 确认密码验证
const validateConfirmPassword = (rule, value, callback) => {
  if (value !== registerForm.password) {
    callback(new Error('两次输入的密码不一致'))
  } else {
    callback()
  }
}

const registerRules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { min: 3, message: '用户名至少3个字符', trigger: 'blur' }
  ],
  name: [
    { required: true, message: '请输入真实姓名', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' },
    { min: 6, message: '密码长度不能小于6位', trigger: 'blur' }
  ],
  confirmPassword: [
    { required: true, message: '请再次输入密码', trigger: 'blur' },
    { validator: validateConfirmPassword, trigger: 'blur' }
  ],
  role: [
    { required: true, message: '请选择角色', trigger: 'change' }
  ]
}

// 粒子动画
let animationId = null
const particles = []

function initParticles() {
  const canvas = particleCanvas.value
  if (!canvas) return
  
  const ctx = canvas.getContext('2d')
  canvas.width = window.innerWidth
  canvas.height = window.innerHeight
  
  particles.length = 0
  for (let i = 0; i < 80; i++) {
    particles.push({
      x: Math.random() * canvas.width,
      y: Math.random() * canvas.height,
      radius: Math.random() * 2 + 1,
      vx: (Math.random() - 0.5) * 0.4,
      vy: (Math.random() - 0.5) * 0.4,
      alpha: Math.random() * 0.4 + 0.1
    })
  }
  
  function animate() {
    ctx.clearRect(0, 0, canvas.width, canvas.height)
    
    particles.forEach((particle, index) => {
      particle.x += particle.vx
      particle.y += particle.vy
      
      if (particle.x < 0 || particle.x > canvas.width) particle.vx *= -1
      if (particle.y < 0 || particle.y > canvas.height) particle.vy *= -1
      
      ctx.beginPath()
      ctx.arc(particle.x, particle.y, particle.radius, 0, Math.PI * 2)
      ctx.fillStyle = `rgba(100, 180, 255, ${particle.alpha})`
      ctx.fill()
      
      particles.slice(index + 1).forEach(otherParticle => {
        const dx = particle.x - otherParticle.x
        const dy = particle.y - otherParticle.y
        const distance = Math.sqrt(dx * dx + dy * dy)
        
        if (distance < 120) {
          ctx.beginPath()
          ctx.moveTo(particle.x, particle.y)
          ctx.lineTo(otherParticle.x, otherParticle.y)
          ctx.strokeStyle = `rgba(100, 180, 255, ${0.12 * (1 - distance / 120)})`
          ctx.stroke()
        }
      })
    })
    
    animationId = requestAnimationFrame(animate)
  }
  
  animate()
}

function handleResize() {
  const canvas = particleCanvas.value
  if (canvas) {
    canvas.width = window.innerWidth
    canvas.height = window.innerHeight
  }
}

// 填充测试账号
function fillTestAccount(type) {
  if (type === 'teacher') {
    loginForm.username = 'teacher001'
    loginForm.password = '123456'
  } else {
    loginForm.username = '2025001001'
    loginForm.password = '123456'
  }
}

// 登录处理
async function handleLogin() {
  if (!loginFormRef.value) return
  
  await loginFormRef.value.validate(async (valid) => {
    if (!valid) return
    
    loginLoading.value = true
    try {
      const success = await userStore.login(loginForm.username, loginForm.password)
      if (success) {
        ElMessage.success('登录成功')
        const redirect = route.query.redirect || '/dashboard'
        router.push(redirect)
      } else {
        ElMessage.error('用户名或密码错误')
      }
    } catch (error) {
      ElMessage.error('登录失败，请稍后重试')
    } finally {
      loginLoading.value = false
    }
  })
}

// 注册处理
async function handleRegister() {
  if (!registerFormRef.value) return
  
  await registerFormRef.value.validate(async (valid) => {
    if (!valid) return
    
    registerLoading.value = true
    try {
      const res = await registerApi({
        username: registerForm.username,
        name: registerForm.name,
        password: registerForm.password,
        role: registerForm.role,
        email: registerForm.email || undefined
      })
      
      if (res.code === 200) {
        ElMessage.success('注册成功，请登录')
        // 切换到登录标签并填充用户名
        activeTab.value = 'login'
        loginForm.username = registerForm.username
        loginForm.password = ''
        // 清空注册表单
        registerFormRef.value.resetFields()
      } else {
        ElMessage.error(res.message || '注册失败')
      }
    } catch (error) {
      ElMessage.error(error.response?.data?.detail || '注册失败，请稍后重试')
    } finally {
      registerLoading.value = false
    }
  })
}

onMounted(() => {
  initParticles()
  window.addEventListener('resize', handleResize)
})

onUnmounted(() => {
  if (animationId) {
    cancelAnimationFrame(animationId)
  }
  window.removeEventListener('resize', handleResize)
})
</script>

<style lang="scss" scoped>
.auth-container {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background: linear-gradient(135deg, #0c1929 0%, #1a365d 50%, #234e52 100%);
  position: relative;
  overflow: hidden;
}

.particle-canvas {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  pointer-events: none;
}

.auth-content {
  position: relative;
  z-index: 10;
  display: flex;
  width: 95%;
  max-width: 1100px;
  min-height: 600px;
  background: rgba(255, 255, 255, 0.03);
  backdrop-filter: blur(20px);
  border-radius: 24px;
  box-shadow: 
    0 25px 80px rgba(0, 0, 0, 0.4),
    inset 0 0 0 1px rgba(255, 255, 255, 0.1);
  overflow: hidden;
  animation: fadeIn 0.8s ease-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

// 左侧介绍区
.auth-left {
  flex: 1;
  padding: 60px 50px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  position: relative;
  background: linear-gradient(135deg, rgba(59, 130, 246, 0.15) 0%, rgba(16, 185, 129, 0.1) 100%);
  border-right: 1px solid rgba(255, 255, 255, 0.08);
}

.brand-section {
  margin-bottom: 50px;
  
  .logo-wrapper {
    position: relative;
    display: inline-block;
    margin-bottom: 24px;
  }
  
  .logo-icon {
    width: 90px;
    height: 90px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, #3b82f6 0%, #10b981 100%);
    border-radius: 22px;
    color: #fff;
    box-shadow: 
      0 15px 40px rgba(59, 130, 246, 0.4),
      0 0 30px rgba(16, 185, 129, 0.2);
    animation: pulse 3s ease-in-out infinite;
  }
  
  .logo-glow {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    width: 120px;
    height: 120px;
    background: radial-gradient(circle, rgba(59, 130, 246, 0.3) 0%, transparent 70%);
    border-radius: 50%;
    animation: glow 3s ease-in-out infinite;
  }
  
  .brand-title {
    font-size: 32px;
    font-weight: 700;
    color: #fff;
    margin-bottom: 8px;
    letter-spacing: 2px;
    text-shadow: 0 2px 20px rgba(59, 130, 246, 0.3);
  }
  
  .brand-subtitle {
    font-size: 28px;
    font-weight: 600;
    background: linear-gradient(90deg, #60a5fa, #34d399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
  }
}

@keyframes pulse {
  0%, 100% {
    transform: scale(1);
    box-shadow: 
      0 15px 40px rgba(59, 130, 246, 0.4),
      0 0 30px rgba(16, 185, 129, 0.2);
  }
  50% {
    transform: scale(1.05);
    box-shadow: 
      0 20px 50px rgba(59, 130, 246, 0.5),
      0 0 40px rgba(16, 185, 129, 0.3);
  }
}

@keyframes glow {
  0%, 100% { opacity: 0.5; transform: translate(-50%, -50%) scale(1); }
  50% { opacity: 0.8; transform: translate(-50%, -50%) scale(1.1); }
}

.features-section {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.feature-item {
  display: flex;
  align-items: center;
  gap: 16px;
  padding: 18px 20px;
  background: rgba(255, 255, 255, 0.05);
  border-radius: 14px;
  border: 1px solid rgba(255, 255, 255, 0.08);
  transition: all 0.3s ease;
  animation: slideIn 0.6s ease-out both;
  
  &:hover {
    background: rgba(255, 255, 255, 0.1);
    transform: translateX(8px);
    border-color: rgba(59, 130, 246, 0.3);
  }
  
  .feature-icon {
    width: 48px;
    height: 48px;
    display: flex;
    align-items: center;
    justify-content: center;
    background: linear-gradient(135deg, rgba(59, 130, 246, 0.2), rgba(16, 185, 129, 0.2));
    border-radius: 12px;
    color: #60a5fa;
  }
  
  .feature-content {
    h3 {
      font-size: 16px;
      font-weight: 600;
      color: #fff;
      margin-bottom: 4px;
    }
    
    p {
      font-size: 13px;
      color: rgba(255, 255, 255, 0.6);
    }
  }
}

@keyframes slideIn {
  from {
    opacity: 0;
    transform: translateX(-30px);
  }
  to {
    opacity: 1;
    transform: translateX(0);
  }
}

.decoration-circles {
  position: absolute;
  width: 100%;
  height: 100%;
  top: 0;
  left: 0;
  pointer-events: none;
  overflow: hidden;
  
  .circle {
    position: absolute;
    border-radius: 50%;
    border: 1px solid rgba(255, 255, 255, 0.1);
    
    &-1 {
      width: 300px;
      height: 300px;
      top: -100px;
      left: -100px;
      animation: rotate 20s linear infinite;
    }
    
    &-2 {
      width: 200px;
      height: 200px;
      bottom: -50px;
      right: -50px;
      animation: rotate 15s linear infinite reverse;
    }
    
    &-3 {
      width: 150px;
      height: 150px;
      top: 50%;
      left: 50%;
      transform: translate(-50%, -50%);
      animation: pulse-ring 3s ease-in-out infinite;
    }
  }
}

@keyframes rotate {
  from { transform: rotate(0deg); }
  to { transform: rotate(360deg); }
}

@keyframes pulse-ring {
  0%, 100% { transform: translate(-50%, -50%) scale(1); opacity: 0.3; }
  50% { transform: translate(-50%, -50%) scale(1.2); opacity: 0.1; }
}

// 右侧表单区
.auth-right {
  width: 420px;
  padding: 50px 40px;
  display: flex;
  flex-direction: column;
  justify-content: center;
  background: rgba(255, 255, 255, 0.98);
}

.form-container {
  width: 100%;
}

// 标签切换
.tab-switch {
  display: flex;
  position: relative;
  background: #f1f5f9;
  border-radius: 12px;
  padding: 4px;
  margin-bottom: 32px;
  
  .tab-btn {
    flex: 1;
    padding: 12px 20px;
    font-size: 15px;
    font-weight: 600;
    color: #64748b;
    background: transparent;
    border: none;
    border-radius: 10px;
    cursor: pointer;
    transition: all 0.3s ease;
    position: relative;
    z-index: 1;
    
    &.active {
      color: #1e40af;
    }
    
    &:hover:not(.active) {
      color: #475569;
    }
  }
  
  .tab-indicator {
    position: absolute;
    top: 4px;
    left: 4px;
    width: calc(50% - 4px);
    height: calc(100% - 8px);
    background: #fff;
    border-radius: 10px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
    transition: transform 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    
    &.slide-right {
      transform: translateX(100%);
    }
  }
}

.form-wrapper {
  min-height: 380px;
}

.auth-form {
  .el-form-item {
    margin-bottom: 22px;
  }
  
  :deep(.el-input__wrapper) {
    border-radius: 12px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);
    padding: 4px 15px;
    transition: all 0.3s ease;
    background: #f8fafc;
    border: 1px solid transparent;
    
    &:hover {
      background: #fff;
      box-shadow: 0 4px 12px rgba(59, 130, 246, 0.12);
    }
    
    &.is-focus {
      background: #fff;
      border-color: #3b82f6;
      box-shadow: 0 4px 16px rgba(59, 130, 246, 0.2);
    }
  }
  
  :deep(.el-input__inner) {
    height: 46px;
    font-size: 14px;
  }
  
  :deep(.el-select) {
    .el-input__wrapper {
      padding: 4px 15px;
    }
  }
}

.submit-btn {
  width: 100%;
  height: 50px;
  font-size: 16px;
  font-weight: 600;
  border-radius: 12px;
  background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
  border: none;
  box-shadow: 0 8px 25px rgba(59, 130, 246, 0.35);
  transition: all 0.3s ease;
  
  &:hover {
    transform: translateY(-2px);
    box-shadow: 0 12px 35px rgba(59, 130, 246, 0.45);
    background: linear-gradient(135deg, #60a5fa 0%, #3b82f6 100%);
  }
  
  &:active {
    transform: translateY(0);
  }
}

// 测试账号
.test-accounts {
  margin-top: 24px;
  padding: 16px;
  background: #f8fafc;
  border-radius: 12px;
  border: 1px dashed #e2e8f0;
  
  .tips-title {
    font-size: 12px;
    color: #94a3b8;
    margin-bottom: 10px;
    font-weight: 500;
  }
  
  .account-item {
    display: flex;
    align-items: center;
    gap: 8px;
    padding: 8px 12px;
    margin-bottom: 6px;
    font-size: 13px;
    color: #64748b;
    background: #fff;
    border-radius: 8px;
    cursor: pointer;
    transition: all 0.2s ease;
    
    &:last-child {
      margin-bottom: 0;
    }
    
    &:hover {
      color: #3b82f6;
      background: #eff6ff;
      transform: translateX(4px);
    }
    
    .el-icon {
      color: #94a3b8;
    }
    
    &:hover .el-icon {
      color: #3b82f6;
    }
  }
}

// 底部
.auth-footer {
  position: absolute;
  bottom: 20px;
  left: 50%;
  transform: translateX(-50%);
  color: rgba(255, 255, 255, 0.4);
  font-size: 12px;
  z-index: 10;
}

// 过渡动画
.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: all 0.3s ease;
}

.fade-slide-enter-from {
  opacity: 0;
  transform: translateX(20px);
}

.fade-slide-leave-to {
  opacity: 0;
  transform: translateX(-20px);
}

// 响应式
@media (max-width: 900px) {
  .auth-content {
    flex-direction: column;
    max-width: 480px;
    min-height: auto;
  }
  
  .auth-left {
    padding: 40px 30px;
    border-right: none;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
  }
  
  .brand-section {
    margin-bottom: 30px;
    text-align: center;
    
    .logo-wrapper {
      margin-bottom: 16px;
    }
    
    .brand-title {
      font-size: 24px;
    }
    
    .brand-subtitle {
      font-size: 20px;
    }
  }
  
  .features-section {
    display: none;
  }
  
  .auth-right {
    width: 100%;
    padding: 30px;
  }
  
  .decoration-circles {
    display: none;
  }
}

@media (max-width: 480px) {
  .auth-content {
    margin: 10px;
    border-radius: 16px;
  }
  
  .auth-left {
    padding: 30px 20px;
  }
  
  .auth-right {
    padding: 20px;
  }
  
  .tab-switch .tab-btn {
    font-size: 14px;
    padding: 10px 16px;
  }
}
</style>
