import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

// 路由配置
const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录', requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('@/views/Layout.vue'),
    redirect: '/dashboard',
    meta: { requiresAuth: true },
    children: [
      // 通用页面
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '工作台' }
      },
      // 教师页面
      {
        path: 'courses',
        name: 'Courses',
        component: () => import('@/views/teacher/CourseList.vue'),
        meta: { title: '课程管理', roles: ['teacher'] }
      },
      {
        path: 'courses/:id',
        name: 'CourseDetail',
        component: () => import('@/views/teacher/CourseDetail.vue'),
        meta: { title: '课程详情', roles: ['teacher'] }
      },
      {
        path: 'courses/:id/students',
        name: 'CourseStudents',
        component: () => import('@/views/teacher/StudentManage.vue'),
        meta: { title: '学生管理', roles: ['teacher'] }
      },
      {
        path: 'courses/:id/grades',
        name: 'CourseGrades',
        component: () => import('@/views/teacher/GradeEntry.vue'),
        meta: { title: '成绩录入', roles: ['teacher'] }
      },
      {
        path: 'courses/:id/analysis',
        name: 'CourseAnalysis',
        component: () => import('@/views/teacher/CourseAnalysis.vue'),
        meta: { title: '学情分析', roles: ['teacher'] }
      },
      {
        path: 'courses/:courseId/student/:studentId',
        name: 'StudentAnalysis',
        component: () => import('@/views/teacher/StudentAnalysis.vue'),
        meta: { title: '学生分析', roles: ['teacher'] }
      },
      {
        path: 'warnings',
        name: 'Warnings',
        component: () => import('@/views/teacher/WarningManage.vue'),
        meta: { title: '预警管理', roles: ['teacher'] }
      },
      {
        path: 'templates',
        name: 'Templates',
        component: () => import('@/views/teacher/TemplateManage.vue'),
        meta: { title: '考核模板', roles: ['teacher'] }
      },
      // 学生页面
      {
        path: 'my-courses',
        name: 'MyCourses',
        component: () => import('@/views/student/MyCourses.vue'),
        meta: { title: '我的课程', roles: ['student'] }
      },
      {
        path: 'my-grades',
        name: 'MyGrades',
        component: () => import('@/views/student/MyGrades.vue'),
        meta: { title: '我的成绩', roles: ['student'] }
      },
      {
        path: 'my-report',
        name: 'MyReport',
        component: () => import('@/views/student/MyReport.vue'),
        meta: { title: '学情报告', roles: ['student'] }
      },
      {
        path: 'messages',
        name: 'Messages',
        component: () => import('@/views/Messages.vue'),
        meta: { title: '消息通知' }
      }
    ]
  },
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFound.vue'),
    meta: { title: '页面不存在' }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  // 设置页面标题
  document.title = to.meta.title ? `${to.meta.title} - 学情分析系统` : '学情分析系统'
  
  const userStore = useUserStore()
  const isAuthenticated = userStore.isAuthenticated
  
  // 需要认证的页面
  if (to.meta.requiresAuth !== false && !isAuthenticated) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
    return
  }
  
  // 已登录用户访问登录页
  if (to.name === 'Login' && isAuthenticated) {
    next({ name: 'Dashboard' })
    return
  }
  
  // 角色权限检查
  if (to.meta.roles && !to.meta.roles.includes(userStore.user?.role)) {
    next({ name: 'Dashboard' })
    return
  }
  
  next()
})

export default router
