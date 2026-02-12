<template>
  <div class="common-layout">
    <div class="background-overlay"></div>
    <el-container class="main-container">
      <el-header class="header">
        <div class="logo">文化遗产系统</div>
        <el-menu mode="horizontal" router :default-active="$route.path" class="menu-transparent">
          <el-menu-item index="/">首页</el-menu-item>
          <el-menu-item index="/heritages">文化遗产</el-menu-item>
          <el-menu-item index="/inheritors">传承人</el-menu-item>
          <el-menu-item index="/map">遗产地图</el-menu-item>
          <el-menu-item v-if="userStore.token" index="/user">个人中心</el-menu-item>
          <el-menu-item v-if="userStore.userInfo.userRole === 'admin'" index="/admin">后台管理</el-menu-item>
        </el-menu>
        <div class="user-actions">
          <template v-if="userStore.token">
            <span class="username">{{ userStore.userInfo.username }}</span>
            <el-button link type="primary" @click="handleLogout">退出</el-button>
          </template>
          <el-button v-else type="primary" @click="$router.push('/login')">登录</el-button>
        </div>
      </el-header>
      <el-main>
        <div class="content-wrapper">
          <router-view />
        </div>
      </el-main>
    </el-container>
    
    <!-- 全局 AI 助手组件 -->
    <AIChat />
  </div>
</template>

<script setup>
import { useUserStore } from '../stores/user'
import { useRouter } from 'vue-router'
import AIChat from '../components/AIChat.vue'

const userStore = useUserStore()
const router = useRouter()

// 退出登录
const handleLogout = () => {
  // 1. 清除本地存储的 Token 和用户信息
  userStore.logout()
  // 2. 跳转回登录页
  router.push('/login')
}
</script>

<style scoped>
.common-layout {
  position: relative;
  width: 100%;
  height: 100vh;
  overflow: hidden;
}

/* 背景图层 */
.background-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-image: url('/bg.jpg');
  background-size: cover;
  background-position: center;
  z-index: 0;
}

.main-container {
  position: relative;
  z-index: 1;
  height: 100%;
}

.header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid rgba(255, 255, 255, 0.3);
  background-color: rgba(255, 255, 255, 0.85); /* 半透明白 */
  backdrop-filter: blur(10px); /* 毛玻璃效果 */
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}

.logo {
  font-size: 24px;
  font-weight: bold;
  color: #5d4037;
  text-shadow: 1px 1px 2px rgba(255, 255, 255, 0.5);
}

.menu-transparent {
  flex: 1;
  margin: 0 20px;
  border-bottom: none;
  background: transparent;
}

.user-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.username {
  font-weight: bold;
  color: #303133;
}

.el-main {
  padding: 20px;
  overflow-y: auto; /* 内容过多时滚动 */
}

/* 内容容器：给主内容加一个半透明背景，防止文字看不清 */
.content-wrapper {
  max-width: 1200px;
  margin: 0 auto;
  min-height: 100%;
  background-image: url('/bg.png'); /* 使用纹理背景 */
  background-color: #fcfcfc; /* 兜底背景色 */
  border-radius: 8px;
  padding: 20px;
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.1);
}
</style>
