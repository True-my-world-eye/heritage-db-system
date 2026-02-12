<template>
  <div class="ai-chat-container">
    <!-- 悬浮按钮 -->
    <div class="float-btn" @click="toggleChat" :class="{ 'active': visible }">
      <img src="/ai_assistant.png" alt="AI助手" class="ai-icon" />
      <div class="pulse-ring"></div>
    </div>

    <!-- 对话框 -->
    <transition name="slide-fade">
      <div v-if="visible" class="chat-window">
        <!-- 标题栏 -->
        <div class="chat-header">
          <div class="header-left">
            <span class="title">书童小助手</span>
          </div>
          <el-icon class="close-btn" @click="toggleChat"><Close /></el-icon>
        </div>

        <!-- 消息列表 -->
        <div class="chat-body" ref="chatBodyRef">
          <div v-for="(msg, index) in messages" :key="index" class="message-row" :class="msg.role">
            <div class="avatar" v-if="msg.role === 'ai'">
              <img src="/ai_assistant.png" />
            </div>
            <div class="bubble">
              <div v-if="msg.loading" class="typing-indicator">
                <span></span><span></span><span></span>
              </div>
              <div v-else v-html="formatContent(msg.content)"></div>
            </div>
            <div class="avatar user-avatar" v-if="msg.role === 'user'">
              <el-icon><UserFilled /></el-icon>
            </div>
          </div>
        </div>

        <!-- 输入框 -->
        <div class="chat-footer">
          <input 
            v-model="input" 
            @keyup.enter="sendMessage"
            placeholder="问问关于文化遗产的问题..." 
            class="chat-input"
            :disabled="loading"
          />
          <button class="send-btn" @click="sendMessage" :disabled="!input.trim() || loading">
            <el-icon><Position /></el-icon>
          </button>
        </div>
      </div>
    </transition>
  </div>
</template>

<script setup>
import { ref, nextTick, onMounted } from 'vue'
import { Close, Position, UserFilled } from '@element-plus/icons-vue'
import request from '../utils/request'
import { ElMessage } from 'element-plus'

const visible = ref(false)
const input = ref('')
const loading = ref(false)
const chatBodyRef = ref(null)

const messages = ref([
  { 
    role: 'ai', 
    content: '在下是文化遗产书童，无论是历史建筑还是非遗技艺，知无不言，言无不尽。' 
  }
])

const toggleChat = () => {
  visible.value = !visible.value
  if (visible.value) {
    scrollToBottom()
  }
}

const scrollToBottom = () => {
  nextTick(() => {
    if (chatBodyRef.value) {
      chatBodyRef.value.scrollTop = chatBodyRef.value.scrollHeight
    }
  })
}

const formatContent = (text) => {
  // 简单的换行处理，后续可扩展 Markdown 支持
  return text.replace(/\n/g, '<br/>')
}

const sendMessage = async () => {
  const text = input.value.trim()
  if (!text || loading.value) return

  // 添加用户消息
  messages.value.push({ role: 'user', content: text })
  input.value = ''
  scrollToBottom()

  // 添加 AI loading 占位
  loading.value = true
  messages.value.push({ role: 'ai', content: '', loading: true })
  scrollToBottom()

  try {
    // AI 响应较慢，单独设置较长的超时时间 (60秒)
    const res = await request.post('ai/chat/', { prompt: text }, { timeout: 60000 })
    
    // 移除 loading 消息
    messages.value.pop()
    
    // 假设后端直接返回百炼的结果结构，这里做兼容处理
    // 如果后端做了封装，可能直接返回 { output: { text: "..." } }
    const reply = res.output?.text || res.message || '书童暂时有些困惑，请稍后再试。'
    
    messages.value.push({ role: 'ai', content: reply })
  } catch (error) {
    messages.value.pop()
    messages.value.push({ role: 'ai', content: '网络抱恙，请检查连接。' })
    console.error(error)
  } finally {
    loading.value = false
    scrollToBottom()
  }
}
</script>

<style scoped>
.ai-chat-container {
  position: fixed;
  bottom: 30px;
  right: 30px;
  z-index: 2000;
  font-family: "KaiTi", "STKaiti", serif; /* 楷体增强古风感 */
}

/* 悬浮球 */
.float-btn {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  background: #fff;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  cursor: pointer;
  position: relative;
  transition: transform 0.3s cubic-bezier(0.175, 0.885, 0.32, 1.275);
  display: flex;
  align-items: center;
  justify-content: center;
  border: 2px solid #8d6e63;
  overflow: visible;
}

.float-btn:hover {
  transform: scale(1.1);
}

.float-btn.active {
  transform: rotate(15deg);
}

.ai-icon {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  object-fit: cover;
  position: relative;
  z-index: 2;
}

/* 呼吸灯效果环 */
.pulse-ring {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  border-radius: 50%;
  border: 2px solid #d7ccc8;
  animation: pulse 2s infinite;
  z-index: 1;
}

@keyframes pulse {
  0% { transform: scale(1); opacity: 0.8; }
  100% { transform: scale(1.5); opacity: 0; }
}

/* 对话窗口 */
.chat-window {
  position: absolute;
  bottom: 80px;
  right: 0;
  width: 350px;
  height: 500px;
  background-color: #fcfcfc;
  background-image: url('data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHdpZHRoPSI0IiBoZWlnaHQ9IjQiPgo8cmVjdCB3aWR0aD0iNCIgaGVpZ2h0PSI0IiBmaWxsPSIjZmZmIi8+CjxyZWN0IHdpZHRoPSIxIiBoZWlnaHQ9IjEiIGZpbGw9IiNmM2YzZjMiLz4KPC9zdmc+'); /* 细微纹理 */
  border-radius: 12px;
  box-shadow: 0 8px 30px rgba(0, 0, 0, 0.12);
  display: flex;
  flex-direction: column;
  overflow: hidden;
  border: 1px solid #dcdfe6;
}

/* 标题栏 */
.chat-header {
  height: 50px;
  background: #5d4037; /* 深褐 */
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 15px;
  background-image: linear-gradient(45deg, #5d4037 25%, #6d4c41 25%, #6d4c41 50%, #5d4037 50%, #5d4037 75%, #6d4c41 75%, #6d4c41 100%);
  background-size: 20px 20px;
}

.title {
  font-weight: bold;
  letter-spacing: 2px;
}

.close-btn {
  cursor: pointer;
  font-size: 18px;
  transition: transform 0.2s;
}

.close-btn:hover {
  transform: rotate(90deg);
}

/* 消息体 */
.chat-body {
  flex: 1;
  padding: 15px;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 15px;
}

.message-row {
  display: flex;
  align-items: flex-start;
  gap: 10px;
  max-width: 90%;
}

.message-row.user {
  align-self: flex-end;
  flex-direction: row-reverse;
}

.avatar {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  overflow: hidden;
  border: 1px solid #eee;
  flex-shrink: 0;
  background: #fff;
}

.avatar img {
  width: 100%;
  height: 100%;
}

.user-avatar {
  background: #8d6e63;
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
}

.bubble {
  padding: 10px 14px;
  border-radius: 8px;
  font-size: 14px;
  line-height: 1.5;
  position: relative;
  word-wrap: break-word;
}

.ai .bubble {
  background: #fdf6e3; /* 米黄 */
  border: 1px solid #eee8d5;
  color: #5d4037;
  border-top-left-radius: 2px;
}

.user .bubble {
  background: #8d6e63; /* 褐色 */
  color: #fff;
  border-top-right-radius: 2px;
}

/* 正在输入动画 */
.typing-indicator span {
  display: inline-block;
  width: 6px;
  height: 6px;
  background-color: #a1887f;
  border-radius: 50%;
  animation: typing 1s infinite;
  margin: 0 2px;
}

.typing-indicator span:nth-child(2) { animation-delay: 0.2s; }
.typing-indicator span:nth-child(3) { animation-delay: 0.4s; }

@keyframes typing {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-5px); }
}

/* 底部输入 */
.chat-footer {
  padding: 10px;
  border-top: 1px solid #eee;
  display: flex;
  gap: 10px;
  background: #fff;
}

.chat-input {
  flex: 1;
  border: 1px solid #dcdfe6;
  border-radius: 20px;
  padding: 8px 15px;
  outline: none;
  font-family: inherit;
  transition: border-color 0.2s;
}

.chat-input:focus {
  border-color: #8d6e63;
}

.send-btn {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  border: none;
  background: #5d4037;
  color: #fff;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: background 0.2s;
}

.send-btn:hover:not(:disabled) {
  background: #4e342e;
}

.send-btn:disabled {
  background: #d7ccc8;
  cursor: not-allowed;
}

/* 动画 */
.slide-fade-enter-active,
.slide-fade-leave-active {
  transition: all 0.3s ease-out;
}

.slide-fade-enter-from,
.slide-fade-leave-to {
  transform: translateY(20px);
  opacity: 0;
}
</style>
