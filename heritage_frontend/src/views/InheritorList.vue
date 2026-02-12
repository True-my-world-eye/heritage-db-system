<template>
  <div class="list-page">
    <div class="page-header">
      <h2>非遗传承人风采</h2>
      <div class="filter-bar">
        <el-input 
          v-model="search" 
          placeholder="搜索传承人或技艺..." 
          style="width: 400px" 
          @keyup.enter="loadData"
        >
          <template #append>
            <el-button @click="loadData">搜索</el-button>
          </template>
        </el-input>
        <el-button type="success" style="margin-left: 20px" :icon="Download" @click="exportData">导出 Excel</el-button>
      </div>
    </div>

    <div class="inheritor-grid" v-loading="loading">
      <el-card v-for="item in list" :key="item.inheritorId" class="inheritor-card" shadow="hover">
        <div class="card-header-bg">
          <el-tag class="skill-tag" effect="dark" type="warning">{{ item.skill }}</el-tag>
        </div>
        <div class="card-content">
          <div class="avatar-container">
            <el-avatar :size="80" :src="item.user_info.userAvatar || defaultAvatar" class="avatar" />
          </div>
          <h3 class="name">{{ item.user_info.nickname || item.user_info.username }}</h3>
          <p class="intro-text">{{ item.skill_intro || '暂无技艺简介' }}</p>
          
          <div class="meta-info">
            <div class="meta-item">
              <span class="label">从业</span>
              <span class="value">{{ item.experienceYears }}年</span>
            </div>
            <div class="meta-divider"></div>
            <div class="meta-item">
              <span class="label">作品</span>
              <span class="value">{{ item.representativeWorks ? '有' : '无' }}</span>
            </div>
          </div>

          <el-button type="primary" round plain class="detail-btn" @click="showDetail(item)">
            查看详情
          </el-button>
        </div>
      </el-card>
    </div>
    <el-empty v-if="!loading && list.length === 0" description="暂无相关数据" />

    <!-- 导出设置弹窗 -->
    <el-dialog v-model="exportDialogVisible" title="导出设置" width="500px">
      <p style="margin-bottom: 15px">请选择要导出的字段：</p>
      <el-checkbox-group v-model="selectedExportFields">
        <el-row>
          <el-col :span="12" v-for="field in EXPORT_FIELDS" :key="field.key" style="margin-bottom: 10px">
            <el-checkbox :label="field.key">{{ field.label }}</el-checkbox>
          </el-col>
        </el-row>
      </el-checkbox-group>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="exportDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="confirmExport">确认导出</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 详情弹窗 -->
    <el-dialog v-model="dialogVisible" title="传承人详情" width="500px">
      <div v-if="currentItem" class="detail-container">
        <div class="header-section">
          <el-avatar :size="80" :src="currentItem.user_info.userAvatar || defaultAvatar" />
          <div class="header-info">
            <h2>{{ currentItem.user_info.nickname || currentItem.user_info.username }}</h2>
            <p class="bio">{{ currentItem.user_info.bio || '暂无个人简介' }}</p>
          </div>
        </div>
        
        <el-descriptions column="1" border class="detail-desc">
          <el-descriptions-item label="擅长技艺">{{ currentItem.skill }}</el-descriptions-item>
          <el-descriptions-item label="从业年限">{{ currentItem.experienceYears }} 年</el-descriptions-item>
          <el-descriptions-item label="技艺简介">{{ currentItem.skill_intro || '暂无' }}</el-descriptions-item>
          <el-descriptions-item label="传承故事">{{ currentItem.inheritance_story || '暂无' }}</el-descriptions-item>
          <el-descriptions-item label="代表作品">{{ currentItem.representativeWorks || '暂无' }}</el-descriptions-item>
        </el-descriptions>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../utils/request'
import * as XLSX from 'xlsx'
import { Download } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const list = ref([])
const loading = ref(false)
const search = ref('')
const defaultAvatar = 'https://cube.elemecdn.com/3/7c/3ea6beec64369c2642b92c6726f1epng.png'

// 导出相关状态
const exportDialogVisible = ref(false)
const selectedExportFields = ref([])
const EXPORT_FIELDS = [
  { key: 'nickname', label: '账号昵称' },
  { key: 'skill', label: '擅长技艺' },
  { key: 'experienceYears', label: '从业年限' },
  { key: 'contact', label: '联系方式' },
  { key: 'skill_intro', label: '技艺简介' },
  { key: 'inheritance_story', label: '传承故事' },
  { key: 'representativeWorks', label: '代表作品' },
  { key: 'auditTime', label: '审核通过时间' }
]

// 详情弹窗控制
const dialogVisible = ref(false)
const currentItem = ref(null)

const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('inheritors/')
    const all = res.results || res
    // 前端筛选：只显示已通过审核的，且支持搜索
    list.value = all.filter(i => {
      const isPassed = i.auditStatus === 'passed'
      const matchSearch = !search.value || 
        (i.user_info.nickname && i.user_info.nickname.includes(search.value)) ||
        i.user_info.username.includes(search.value) || 
        i.skill.includes(search.value)
      return isPassed && matchSearch
    })
  } finally {
    loading.value = false
  }
}

const showDetail = (item) => {
  currentItem.value = item
  dialogVisible.value = true
}

const exportData = () => {
  if (list.value.length === 0) return
  // 默认全选
  selectedExportFields.value = EXPORT_FIELDS.map(f => f.key)
  exportDialogVisible.value = true
}

const confirmExport = () => {
  if (selectedExportFields.value.length === 0) {
    ElMessage.warning('请至少选择一个字段')
    return
  }

  // 提取需要导出的字段
  const data = list.value.map(item => {
    const row = {}
    if (selectedExportFields.value.includes('nickname')) row['账号昵称'] = item.user_info.nickname || item.user_info.username
    if (selectedExportFields.value.includes('skill')) row['擅长技艺'] = item.skill
    if (selectedExportFields.value.includes('experienceYears')) row['从业年限'] = item.experienceYears
    if (selectedExportFields.value.includes('contact')) row['联系方式'] = item.contact
    if (selectedExportFields.value.includes('skill_intro')) row['技艺简介'] = item.skill_intro
    if (selectedExportFields.value.includes('inheritance_story')) row['传承故事'] = item.inheritance_story
    if (selectedExportFields.value.includes('representativeWorks')) row['代表作品'] = item.representativeWorks
    if (selectedExportFields.value.includes('auditTime')) row['审核通过时间'] = item.auditTime ? new Date(item.auditTime).toLocaleDateString() : ''
    
    return row
  })
  
  const ws = XLSX.utils.json_to_sheet(data)
  const wb = XLSX.utils.book_new()
  XLSX.utils.book_append_sheet(wb, ws, 'InheritorList')
  XLSX.writeFile(wb, '传承人名录.xlsx')
  
  exportDialogVisible.value = false
}

onMounted(loadData)
</script>

<style scoped>
.list-page {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}
.page-header {
  margin-bottom: 40px;
  text-align: center;
}
.page-header h2 {
  font-size: 28px;
  color: #303133;
  margin-bottom: 20px;
}

.inheritor-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(280px, 1fr));
  gap: 25px;
  padding: 10px;
}

.inheritor-card {
  border: none;
  border-radius: 12px;
  overflow: hidden;
  transition: all 0.3s ease;
  position: relative;
  background: #fff;
}
.inheritor-card:hover {
  transform: translateY(-8px);
  box-shadow: 0 12px 24px rgba(0, 0, 0, 0.1);
}

/* 卡片顶部背景 */
.card-header-bg {
  height: 80px;
  background: linear-gradient(135deg, #fdfbf7 0%, #f5f0e6 100%);
  position: relative;
}
.skill-tag {
  position: absolute;
  top: 15px;
  right: 15px;
  border-radius: 12px;
  font-weight: bold;
}

/* 卡片内容区域 */
.card-content {
  padding: 0 20px 25px;
  margin-top: -40px; /* 让头像上浮 */
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
}

.avatar-container {
  padding: 4px;
  background: #fff;
  border-radius: 50%;
  box-shadow: 0 4px 12px rgba(0,0,0,0.08);
}

.name {
  margin: 15px 0 8px;
  font-size: 20px;
  font-weight: 600;
  color: #303133;
}

.intro-text {
  font-size: 13px;
  color: #606266;
  line-height: 1.6;
  text-align: center;
  margin: 0 0 20px;
  height: 42px; /* 限制高度，显示两行 */
  overflow: hidden;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  width: 100%;
}

/* 元信息统计栏 */
.meta-info {
  display: flex;
  justify-content: center;
  align-items: center;
  width: 100%;
  margin-bottom: 20px;
  padding: 12px 0;
  background: #f8f9fa;
  border-radius: 8px;
}
.meta-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex: 1;
}
.meta-item .label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
}
.meta-item .value {
  font-size: 16px;
  font-weight: bold;
  color: #303133;
}
.meta-divider {
  width: 1px;
  height: 20px;
  background: #e4e7ed;
}

.detail-btn {
  width: 120px;
  transition: all 0.3s;
}
.detail-btn:hover {
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(64, 158, 255, 0.3);
}

/* 详情弹窗样式保持不变 */
.detail-container {
  padding: 0 10px;
}
.header-section {
  display: flex;
  align-items: center;
  gap: 20px;
  margin-bottom: 20px;
}
.header-info h2 {
  margin: 0 0 5px 0;
}
.bio {
  color: #666;
  font-size: 14px;
  margin: 0;
}
.detail-desc :deep(.el-descriptions__label) {
  width: 100px;
}
</style>
