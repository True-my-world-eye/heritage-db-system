<template>
  <div class="register-container">
    <el-card class="register-card">
      <template #header>
        <div class="card-header">
          <span>文化遗产系统 · 注册</span>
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
          <el-input v-model="form.confirmPassword" type="password" placeholder="确认密码" prefix-icon="Lock" show-password />
        </el-form-item>
        <el-form-item>
          <el-input v-model="form.phone" placeholder="手机号" prefix-icon="Iphone" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleRegister" :loading="loading" class="register-btn">注册</el-button>
        </el-form-item>
        <div class="form-footer">
          <el-button link type="primary" @click="$router.push('/login')">已有账号？立即登录</el-button>
        </div>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import request from '../utils/request'
import { ElMessage } from 'element-plus'
import { User, Lock, Iphone } from '@element-plus/icons-vue'

const router = useRouter()
const form = ref({ username: '', password: '', confirmPassword: '', phone: '' })
const loading = ref(false)

const handleRegister = async () => {
  if (!form.value.username || !form.value.password) {
    ElMessage.warning('请填写完整信息')
    return
  }
  if (form.value.password !== form.value.confirmPassword) {
    ElMessage.warning('两次密码不一致')
    return
  }

  loading.value = true
  try {
    await request.post('users/', {
      username: form.value.username,
      password: form.value.password,
      phone: form.value.phone
    })
    ElMessage.success('注册成功，请登录')
    router.push('/login')
  } catch (error) {
    // 处理后端返回的密码强度错误
    if (error.response && error.response.data) {
      // 尝试提取错误信息
      const data = error.response.data
      
      // 处理数组形式的错误信息（如 password: [...]）
      // 或对象形式的详细错误
      
      let errorMsg = ''
      
      if (data.password) {
        errorMsg = `密码错误：${Array.isArray(data.password) ? data.password.join('，') : data.password}`
      } else if (data.username) {
         errorMsg = `用户名错误：${Array.isArray(data.username) ? data.username.join('，') : data.username}`
      } else if (data.phone) {
         errorMsg = `手机号错误：${Array.isArray(data.phone) ? data.phone.join('，') : data.phone}`
      } else if (data.non_field_errors) {
         // 全局错误
         errorMsg = Array.isArray(data.non_field_errors) ? data.non_field_errors.join('，') : data.non_field_errors
      } else {
         // 兜底：尝试获取第一个错误
         const keys = Object.keys(data)
         if (keys.length > 0) {
             const firstKey = keys[0]
             const firstVal = data[firstKey]
             errorMsg = `${firstKey}: ${Array.isArray(firstVal) ? firstVal.join('，') : firstVal}`
         } else {
             errorMsg = '注册失败，请检查输入'
         }
      }
      
      ElMessage.error(errorMsg)
      
    } else {
      console.error(error)
      ElMessage.error('注册请求失败')
    }
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.register-container {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
  width: 100%;
  background-image: url('/bg.jpg');
  background-size: cover;
  background-position: center;
}

.register-card {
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

.register-btn {
  width: 100%;
  font-weight: bold;
  letter-spacing: 2px;
}

.form-footer {
  text-align: center;
  margin-top: -10px;
}
</style>