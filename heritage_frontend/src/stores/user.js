import { defineStore } from 'pinia'
import { ref } from 'vue'

/**
 * 用户状态管理 (Pinia)
 * 用于全局共享用户信息和 Token，并实现持久化存储
 */
export const useUserStore = defineStore('user', () => {
  // 1. 定义状态 (State)
  // 从 LocalStorage 读取，确保刷新页面后状态不丢失
  const token = ref(localStorage.getItem('token') || '')
  const userInfo = ref(JSON.parse(localStorage.getItem('userInfo') || '{}'))

  // 2. 定义行为 (Actions)
  
  // 设置 Token 并持久化
  function setToken(newToken) {
    token.value = newToken
    localStorage.setItem('token', newToken)
  }

  // 设置用户信息并持久化
  function setUserInfo(info) {
    userInfo.value = info
    localStorage.setItem('userInfo', JSON.stringify(info))
  }

  // 退出登录：清空所有状态和本地存储
  function logout() {
    token.value = ''
    userInfo.value = {}
    localStorage.removeItem('token')
    localStorage.removeItem('userInfo')
  }

  // 返回需要暴露给外部使用的属性和方法
  return { token, userInfo, setToken, setUserInfo, logout }
})
