import axios from 'axios'
import { ElMessage } from 'element-plus'
import { useUserStore } from '../stores/user'

/**
 * Axios 请求封装
 * 统一处理请求配置、Token 携带、响应拦截、错误提示
 */

// 创建 Axios 实例
const service = axios.create({
  // 后端接口的基础地址，开发环境通常为 localhost:8000
  baseURL: 'http://127.0.0.1:8000/api/',
  // 请求超时时间（毫秒），超过此时间请求会自动中断
  timeout: 5000
})

// 请求拦截器：在请求发送给后端之前做一些处理
service.interceptors.request.use(
  config => {
    // 获取用户状态 Store
    const userStore = useUserStore()
    // 如果用户已登录（有 Token），则在请求头中添加 Authorization 字段
    // 格式通常为: Bearer <token_string>
    if (userStore.token) {
      config.headers['Authorization'] = `Bearer ${userStore.token}`
    }
    return config
  },
  error => {
    // 请求配置出错时的处理
    return Promise.reject(error)
  }
)

// 响应拦截器：在收到后端响应后做一些处理
service.interceptors.response.use(
  response => {
    // 如果响应状态码是 2xx，直接返回数据部分 (response.data)
    // 这样在组件中调用 API 时，拿到的直接是数据，不需要再 .data
    return response.data
  },
  error => {
    // 处理 HTTP 错误状态码
    if (error.response) {
        // 401 表示未授权（Token 过期或无效）
        if (error.response.status === 401) {
            const userStore = useUserStore()
            userStore.logout() // 清除本地 Token
            ElMessage.error('登录过期，请重新登录')
            // 可以在这里跳转到登录页，或者由路由守卫处理
        } else {
            // 其他错误（如 400 参数错误, 500 服务器错误）
            // 优先显示后端返回的错误信息 (detail 或 error 字段)，如果没有则显示默认提示
            ElMessage.error(error.response.data.detail || error.response.data.error || '请求失败')
        }
    } else {
        // 网络错误（如断网、服务器宕机）
        ElMessage.error('网络错误，请检查连接')
    }
    return Promise.reject(error)
  }
)

export default service
