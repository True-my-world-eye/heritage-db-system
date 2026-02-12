<template>
  <div class="user-center">
    <el-row :gutter="20">
      <!-- 左侧：个人信息卡片 -->
      <el-col :span="8">
        <el-card class="info-card">
          <div class="avatar-wrapper">
            <el-upload
              class="avatar-uploader"
              :show-file-list="false"
              :http-request="uploadAvatar"
            >
              <div class="avatar-container">
                <el-avatar :size="100" :src="userStore.userInfo.userAvatar || defaultAvatar" />
                <div class="avatar-mask">
                  <el-icon><Camera /></el-icon>
                  <span>更换</span>
                </div>
              </div>
            </el-upload>
            <h2 class="username">{{ userStore.userInfo.nickname || userStore.userInfo.username }}</h2>
            <el-tag :type="roleTagType">{{ roleName }}</el-tag>
          </div>
          <el-divider />
          <el-descriptions column="1" border v-if="!isEdit">
            <template #extra>
              <el-button type="primary" link @click="isEdit = true">编辑资料</el-button>
            </template>
            <!-- 替换为账号昵称 -->
            <el-descriptions-item label="账号昵称">{{ userStore.userInfo.nickname || userStore.userInfo.username }}</el-descriptions-item>
            <el-descriptions-item label="手机号">{{ userStore.userInfo.phone || '未绑定' }}</el-descriptions-item>
            <el-descriptions-item label="邮箱">{{ userStore.userInfo.email || '未绑定' }}</el-descriptions-item>
            <el-descriptions-item label="个人简介">{{ userStore.userInfo.bio || '暂无' }}</el-descriptions-item>
            <el-descriptions-item label="注册时间">{{ formatDate(userStore.userInfo.date_joined) }}</el-descriptions-item>
          </el-descriptions>
          
          <!-- 编辑表单 -->
          <el-form v-else :model="editForm" label-width="60px">
            <el-form-item label="昵称">
              <el-input v-model="editForm.nickname" />
            </el-form-item>
            <el-form-item label="简介">
              <el-input v-model="editForm.bio" type="textarea" :rows="2" />
            </el-form-item>
            <el-form-item label="手机号">
              <el-input v-model="editForm.phone" />
            </el-form-item>
            <el-form-item label="邮箱">
              <el-input v-model="editForm.email" />
            </el-form-item>
            <div style="text-align: center">
              <el-button size="small" @click="isEdit = false">取消</el-button>
              <el-button size="small" type="primary" @click="saveProfile">保存</el-button>
            </div>
          </el-form>

          <!-- 传承人认证状态 -->
          <div class="certification-status" v-if="userStore.userInfo.userRole === 'inheritor'">
            <el-divider>认证项目</el-divider>
            <div v-for="item in myHeritages" :key="item.inheritorId" class="cert-tag">
              <el-tag effect="dark" type="success">
                {{ item.heritage?.heritageName || item.skill }}
              </el-tag>
            </div>
          </div>

          <div class="action-wrapper">
            <el-button 
              type="primary" 
              class="full-width" 
              @click="showInheritorForm = true"
            >
              申请成为传承人
            </el-button>
          </div>
        </el-card>
      </el-col>

      <!-- 右侧：互动记录与内容 -->
      <el-col :span="16">
        <el-card class="content-card">
          <el-tabs v-model="activeTab">
            <el-tab-pane label="我的互动" name="interaction">
              <div v-if="interactions.length > 0" class="interaction-list">
                <el-timeline>
                  <el-timeline-item
                    v-for="item in interactions"
                    :key="item.interactionId"
                    :timestamp="formatDate(item.interactionTime)"
                    placement="top"
                  >
                    <el-card class="interaction-item" shadow="hover">
                      <h4>{{ getActionName(item.interactionType) }}了 <span class="highlight">{{ item.heritage?.heritageName || '未知遗产' }}</span></h4>
                      <p v-if="item.content">{{ item.content }}</p>
                      <el-rate v-if="item.rating" v-model="item.rating" disabled text-color="#ff9900" />
                    </el-card>
                  </el-timeline-item>
                </el-timeline>
              </div>
              <el-empty v-else description="暂无互动记录" />
            </el-tab-pane>
          </el-tabs>
        </el-card>
      </el-col>
    </el-row>

    <!-- 传承人申请弹窗 -->
    <el-dialog v-model="showInheritorForm" title="传承人认证申请" width="600px">
      <el-form :model="inheritorForm" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="关联遗产" prop="heritage">
          <el-select 
            v-model="inheritorForm.heritage" 
            filterable 
            remote 
            :remote-method="searchHeritages"
            placeholder="请输入遗产名称搜索"
            :loading="heritageLoading"
          >
            <el-option
              v-for="item in heritageOptions"
              :key="item.heritageId"
              :label="item.heritageName"
              :value="item.heritageId"
            />
          </el-select>
        </el-form-item>
        
        <el-form-item label="擅长技艺" prop="skill">
          <el-input v-model="inheritorForm.skill" placeholder="如：剪纸、皮影戏（可填具体工序）" />
        </el-form-item>
        
        <el-form-item label="技艺简介" prop="skill_intro">
          <el-input 
            v-model="inheritorForm.skill_intro" 
            type="textarea" 
            :rows="3" 
            placeholder="请简要描述该技艺的历史渊源或特点..." 
          />
        </el-form-item>

        <el-form-item label="联系方式" prop="contact">
          <el-input v-model="inheritorForm.contact" placeholder="手机号或邮箱" />
        </el-form-item>

        <el-form-item label="从业年限" prop="experienceYears">
          <el-input-number v-model="inheritorForm.experienceYears" :min="0" :max="100" /> 年
        </el-form-item>

        <el-form-item label="代表作品" prop="representativeWorks">
          <el-input 
            v-model="inheritorForm.representativeWorks" 
            type="textarea" 
            :rows="2" 
            placeholder="请列举您的代表性作品..." 
          />
        </el-form-item>

        <el-form-item label="传承故事" prop="inheritance_story">
          <el-input 
            v-model="inheritorForm.inheritance_story" 
            type="textarea" 
            :rows="3" 
            placeholder="请讲述您的学艺经历或传承故事..." 
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="showInheritorForm = false">取消</el-button>
          <el-button type="primary" @click="submitApplication">提交申请</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useUserStore } from '../stores/user'
import request from '../utils/request'
import { ElMessage } from 'element-plus'
import { Camera } from '@element-plus/icons-vue'

const userStore = useUserStore()
const defaultAvatar = 'https://cube.elemecdn.com/3/7c/3ea6beec64369c2642b92c6726f1epng.png'
const activeTab = ref('interaction')
const showInheritorForm = ref(false)
const formRef = ref(null)
const interactions = ref([])
const myHeritages = ref([]) // 我已认证的遗产

// 编辑资料相关
const isEdit = ref(false)
const editForm = ref({
  phone: userStore.userInfo.phone,
  email: userStore.userInfo.email,
  nickname: userStore.userInfo.nickname || userStore.userInfo.username,
  bio: userStore.userInfo.bio
})

// 遗产搜索相关
const heritageLoading = ref(false)
const heritageOptions = ref([])

// 表单数据
const inheritorForm = ref({
  heritage: null,
  skill: '',
  skill_intro: '',
  contact: '',
  experienceYears: 0,
  representativeWorks: '',
  inheritance_story: ''
})

// 表单验证规则
const rules = {
  heritage: [{ required: true, message: '请选择关联的文化遗产', trigger: 'change' }],
  skill: [{ required: true, message: '请输入擅长技艺', trigger: 'blur' }],
  contact: [{ required: true, message: '请输入联系方式', trigger: 'blur' }],
  skill_intro: [{ required: true, message: '请填写技艺简介', trigger: 'blur' }],
  inheritance_story: [{ required: true, message: '请填写传承故事', trigger: 'blur' }]
}

// 角色显示
const roleName = computed(() => {
  const map = { user: '普通用户', inheritor: '传承人', admin: '管理员' }
  return map[userStore.userInfo.userRole] || '未知'
})

const roleTagType = computed(() => {
  const map = { user: 'info', inheritor: 'success', admin: 'danger' }
  return map[userStore.userInfo.userRole] || ''
})

// 上传头像
const uploadAvatar = async (options) => {
  const formData = new FormData()
  formData.append('file', options.file)
  try {
    const res = await request.post('users/upload_avatar/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    // 更新本地 Store
    userStore.userInfo.userAvatar = res.url
    ElMessage.success('头像更新成功')
  } catch (e) {
    ElMessage.error('上传失败')
  }
}

// 保存资料
const saveProfile = async () => {
  try {
    await request.patch(`users/${userStore.userInfo.userId}/`, editForm.value)
    // 更新本地 Store
    userStore.userInfo.phone = editForm.value.phone
    userStore.userInfo.email = editForm.value.email
    userStore.userInfo.nickname = editForm.value.nickname
    userStore.userInfo.bio = editForm.value.bio
    isEdit.value = false
    ElMessage.success('资料保存成功')
  } catch (e) {
    //
  }
}

// 搜索遗产
const searchHeritages = async (query) => {
  heritageLoading.value = true
  try {
    const params = query ? { search: query } : {}
    const res = await request.get('heritages/', { params })
    // 兼容分页和不分页的返回格式
    heritageOptions.value = Array.isArray(res) ? res : (res.results || [])
  } finally {
    heritageLoading.value = false
  }
}

// 加载互动记录和传承记录
const loadData = async () => {
  try {
    // 互动
    const res = await request.get('interactions/my_interactions/')
    interactions.value = res.results || res
    
    // 传承记录 (只显示自己已通过的)
    const inhRes = await request.get('inheritors/')
    const inhList = inhRes.results || inhRes
    // 过滤条件：必须是当前用户的申请，且状态为通过
    myHeritages.value = inhList.filter(i => 
      i.auditStatus === 'passed' && i.user === userStore.userInfo.userId
    )
  } catch (e) {
    console.error(e)
  }
}

// 提交申请
const submitApplication = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (valid) {
      try {
        await request.post('inheritors/', {
          ...inheritorForm.value,
          // 确保 heritage 发送的是 ID
          heritage_id: inheritorForm.value.heritage
        })
        ElMessage.success('申请已提交，请耐心等待管理员审核')
        showInheritorForm.value = false
      } catch (e) {
        // 错误由拦截器处理
      }
    }
  })
}

// 格式化时间
const formatDate = (str) => {
  if (!str) return '-'
  return new Date(str).toLocaleString()
}

const getActionName = (type) => {
  const map = { collect: '收藏', checkin: '打卡', comment: '评论' }
  return map[type] || type
}

onMounted(() => {
  loadData()
  // 预加载一些遗产选项
  searchHeritages('') 
})
</script>

<style scoped>
.user-center {
  padding: 20px 0;
}

.info-card {
  text-align: center;
  padding-bottom: 20px;
}

.avatar-wrapper {
  padding: 20px 0;
  display: flex;
  flex-direction: column;
  align-items: center;
}

/* 头像上传样式 */
.avatar-container {
  position: relative;
  width: 100px;
  height: 100px;
  border-radius: 50%;
  overflow: hidden;
  cursor: pointer;
}
.avatar-mask {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background: rgba(0,0,0,0.5);
  color: white;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  opacity: 0;
  transition: opacity 0.3s;
}
.avatar-container:hover .avatar-mask {
  opacity: 1;
}

.username {
  margin: 10px 0;
  color: #303133;
}

.action-wrapper {
  margin-top: 20px;
  padding: 0 20px;
}

.full-width {
  width: 100%;
}

.content-card {
  min-height: 500px;
}

.interaction-list {
  padding: 20px;
}

.highlight {
  color: #409eff;
  font-weight: bold;
}

.cert-tag {
  margin: 5px;
  display: inline-block;
}
</style>
