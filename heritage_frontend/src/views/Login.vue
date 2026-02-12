<template>
  <div class="login-container">
    <el-card class="login-card">
      <template #header>
        <div class="card-header">
          <span>文化遗产系统 · 登录</span>
        </div>
      </template>
      <el-form :model="form" label-width="0" size="large">
        <el-form-item>
          <el-input v-model="form.username" placeholder="用户名" prefix-icon="User" />
        </el-form-item>
        <el-form-item>
          <el-input v-model="form.password" type="password" placeholder="密码" prefix-icon="Lock" show-password />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleLogin" :loading="loading" class="login-btn">登录</el-button>
        </el-form-item>
        <div class="form-footer">
          <el-button link type="primary" @click="$router.push('/register')">没有账号？立即注册</el-button>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import request from '../utils/request'
import { ElMessage } from 'element-plus'
import { User, Lock } from '@element-plus/icons-vue'

// 初始化路由实例，用于页面跳转
const router = useRouter()
// 初始化用户状态 Store
const userStore = useUserStore()

// 定义响应式表单数据
const form = ref({ username: '', password: '' })
// 定义加载状态，防止重复点击
const loading = ref(false)

// 处理登录逻辑
const handleLogin = async () => {
  // 校验表单（简单校验）
  if (!form.value.username || !form.value.password) {
    ElMessage.warning('请输入用户名和密码')
    return
  }

  loading.value = true // 开启加载动画
  try {
    // 发送登录请求 (POST /api/token/)
    // res 包含了 access (token) 和用户信息
    const res = await request.post('token/', form.value)
    
    // 1. 将 Token 存入 Store 和 LocalStorage
    userStore.setToken(res.access)
    
    // 2. 将用户信息存入 Store 和 LocalStorage
    userStore.setUserInfo({
      userId: res.userId,
      username: res.username,
      nickname: res.nickname, // 新增
      bio: res.bio,           // 新增
      userRole: res.userRole,
      userAvatar: res.userAvatar
    })
    
    ElMessage.success('登录成功')
    
    // 3. 跳转到首页
    router.push('/')
  } catch (error) {
    // 错误处理
    if (error.response && error.response.status === 401) {
      ElMessage.error('用户名或密码错误')
    } else {
      console.error(error)
    }
  } finally {
    loading.value = false // 关闭加载动画
  }
}
</script>

<style scoped>
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  width: 100%;
  background-image: url('/bg.jpg');
  background-size: cover;
  background-position: center;
}

.login-card {
  width: 400px;
  background-color: rgba(255, 255, 255, 0.9);
  backdrop-filter: blur(10px);
  border-radius: 12px;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.2);
  border: 1px solid rgba(255, 255, 255, 0.5);
}

.card-header {
  text-align: center;
  font-size: 20px;
  font-weight: bold;
  color: #303133;
  padding: 10px 0;
}

.login-btn {
  width: 100%;
  font-weight: bold;
  letter-spacing: 2px;
}

.form-footer {
  text-align: center;
  margin-top: -10px;
}
</style>
