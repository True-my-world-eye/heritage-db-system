import { createRouter, createWebHistory } from 'vue-router'
import { useUserStore } from '../stores/user'

/**
 * 路由配置
 */
const router = createRouter({
  // 使用 HTML5 历史模式
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      component: () => import('../views/Layout.vue'), // 公共布局组件
      children: [
        // 首页列表
        { path: '', component: () => import('../views/Home.vue') },
        // 地图展示页
        { path: 'map', component: () => import('../views/Map.vue') },
        // 遗产详情页 (动态参数 :id)
        { path: 'heritage/:id', component: () => import('../views/HeritageDetail.vue') },
        // 查阅列表页
        { path: 'heritages', component: () => import('../views/HeritageList.vue') },
        { path: 'inheritors', component: () => import('../views/InheritorList.vue') },
        // 个人中心 (需要登录)
        { 
          path: 'user', 
          component: () => import('../views/UserCenter.vue'), 
          meta: { requiresAuth: true } 
        },
        // 后台管理 (需要管理员权限)
        { 
          path: 'admin', 
          component: () => import('../views/AdminDashboard.vue'), 
          meta: { requiresAdmin: true } 
        },
        // 后台管理子页面
        {
          path: 'admin/heritages',
          component: () => import('../views/AdminHeritage.vue'),
          meta: { requiresAdmin: true }
        },
        {
          path: 'admin/users',
          component: () => import('../views/AdminUser.vue'),
          meta: { requiresAdmin: true }
        },
        {
          path: 'admin/inheritors',
          component: () => import('../views/AdminInheritor.vue'),
          meta: { requiresAdmin: true }
        }
      ]
    },
    {
      path: '/login',
      component: () => import('../views/Login.vue')
    },
    {
      path: '/register',
      component: () => import('../views/Register.vue')
    }
  ]
})

/**
 * 全局路由守卫
 * 在每次页面跳转前执行权限校验
 */
router.beforeEach((to, from, next) => {
  const userStore = useUserStore()
  
  // 1. 检查目标页面是否需要登录
  if (to.meta.requiresAuth && !userStore.token) {
    next('/login') // 未登录则强制跳转到登录页
  } 
  // 2. 检查目标页面是否需要管理员权限
  else if (to.meta.requiresAdmin && userStore.userInfo.userRole !== 'admin') {
    next('/') // 权限不足则跳转到首页
  } 
  // 3. 正常放行
  else {
    next()
  }
})

export default router
