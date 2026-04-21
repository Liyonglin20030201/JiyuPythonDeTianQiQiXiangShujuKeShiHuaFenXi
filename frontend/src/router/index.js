import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '@/stores/user'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { title: '登录', requiresAuth: false }
  },
  {
    path: '/register',
    name: 'Register',
    component: () => import('@/views/Register.vue'),
    meta: { title: '注册', requiresAuth: false }
  },
  {
    path: '/',
    name: 'Layout',
    component: () => import('@/layouts/MainLayout.vue'),
    redirect: '/dashboard',
    children: [
      {
        path: 'dashboard',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue'),
        meta: { title: '仪表盘', requiresAuth: true }
      },
      {
        path: 'realtime',
        name: 'RealtimeWeather',
        component: () => import('@/views/RealtimeWeather.vue'),
        meta: { title: '实时天气', requiresAuth: true }
      },
      {
        path: 'history',
        name: 'HistoryQuery',
        component: () => import('@/views/HistoryQuery.vue'),
        meta: { title: '历史查询', requiresAuth: true }
      },
      {
        path: 'analysis',
        name: 'VisualAnalysis',
        component: () => import('@/views/VisualAnalysis.vue'),
        meta: { title: '可视化分析', requiresAuth: true }
      },
      {
        path: 'reports',
        name: 'Reports',
        component: () => import('@/views/Reports.vue'),
        meta: { title: '报表管理', requiresAuth: true }
      },
      {
        path: 'cities',
        name: 'CityManage',
        component: () => import('@/views/CityManage.vue'),
        meta: { title: '城市管理', requiresAuth: true, requiresAdmin: true }
      },
      {
        path: 'users',
        name: 'UserManage',
        component: () => import('@/views/UserManage.vue'),
        meta: { title: '用户管理', requiresAuth: true, requiresAdmin: true }
      },
      {
        path: 'system',
        name: 'SystemManage',
        component: () => import('@/views/SystemManage.vue'),
        meta: { title: '系统管理', requiresAuth: true, requiresAdmin: true }
      }
    ]
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach(async (to, from, next) => {
  document.title = to.meta.title ? `${to.meta.title} - 天气数据分析系统` : '天气数据分析系统'

  const userStore = useUserStore()
  const requiresAuth = to.meta.requiresAuth !== false
  const requiresAdmin = to.meta.requiresAdmin

  if (requiresAuth && !userStore.isLoggedIn) {
    next({ name: 'Login', query: { redirect: to.fullPath } })
    return
  }

  if (requiresAuth && userStore.isLoggedIn && !userStore.userInfo) {
    const success = await userStore.fetchUserInfo()
    if (!success) {
      userStore.logout()
      next({ name: 'Login' })
      return
    }
  }

  if (requiresAdmin && !userStore.isAdmin) {
    next({ name: 'Dashboard' })
    return
  }

  next()
})

export default router
