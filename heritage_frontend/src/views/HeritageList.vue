<template>
  <div class="list-page">
    <div class="page-header">
      <h2>文化遗产名录</h2>
      <div class="filter-bar">
        <el-input 
          v-model="search" 
          placeholder="搜索遗产名称..." 
          style="width: 300px" 
          @keyup.enter="loadData"
        >
          <template #append>
            <el-button @click="loadData">搜索</el-button>
          </template>
        </el-input>
        <el-radio-group v-model="typeFilter" @change="loadData" style="margin-left: 20px">
          <el-radio-button label="">全部</el-radio-button>
          <el-radio-button label="building">历史建筑</el-radio-button>
          <el-radio-button label="intangible">非遗</el-radio-button>
          <el-radio-button label="store">老字号</el-radio-button>
        </el-radio-group>
        <el-button type="success" style="margin-left: 20px" :icon="Download" @click="exportData">导出 Excel</el-button>
      </div>
    </div>

    <div class="heritage-grid" v-loading="loading">
      <el-card 
        v-for="item in list" 
        :key="item.heritageId" 
        class="heritage-card"
        :body-style="{ padding: '0px' }"
        @click="$router.push(`/heritage/${item.heritageId}`)"
      >
        <div class="card-content-wrapper">
          <div class="image-wrapper">
            <img v-if="item.medias && item.medias.length > 0" :src="item.medias[0].mediaUrl" class="image" />
            <div v-else class="placeholder">暂无图片</div>
          </div>
          <div class="info-wrapper">
            <h3 class="card-title" :title="item.heritageName">{{ item.heritageName }}</h3>
            <div class="card-meta">
              <el-tag 
                size="small" 
                :type="getTypeTagType(item.heritageType)"
                effect="dark" 
                class="type-tag"
              >
                {{ getTypeName(item.heritageType) }}
              </el-tag>
              <span class="address" :title="item.address">
                <el-icon><Location /></el-icon> {{ item.address }}
              </span>
            </div>
          </div>
        </div>
      </el-card>
    </div>
    <el-empty v-if="!loading && (!list || list.length === 0)" description="暂无相关数据" />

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
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../utils/request'
import { Location, Download } from '@element-plus/icons-vue'
import * as XLSX from 'xlsx'
import { ElMessage } from 'element-plus'

const list = ref([])
const loading = ref(false)
const search = ref('')
const typeFilter = ref('')

// 导出相关状态
const exportDialogVisible = ref(false)
const selectedExportFields = ref([])
const EXPORT_FIELDS = [
  { key: 'heritageName', label: '遗产名称' },
  { key: 'heritageType', label: '类型' },
  { key: 'address', label: '地址' },
  { key: 'protectionLevel', label: '保护等级' },
  { key: 'introduction', label: '简介' },
  { key: 'status', label: '状态' },
  { key: 'longitude', label: '经度' },
  { key: 'latitude', label: '纬度' }
]

const getTypeName = (type) => {
  const map = { building: '历史建筑', intangible: '非遗', store: '老字号' }
  return map[type] || type
}

const getTypeTagType = (type) => {
  const map = { building: '', intangible: 'success', store: 'warning' }
  return map[type] || 'info'
}

const loadData = async () => {
  loading.value = true
  try {
    const params = { search: search.value }
    if (typeFilter.value) {
      params.type = typeFilter.value
    }
    const res = await request.get('heritages/', { params })
    // 兼容后端返回结构：如果直接返回列表则直接赋值，如果返回分页结构(results)则取results
    list.value = Array.isArray(res) ? res : (res.results || [])
  } catch (error) {
    console.error('Failed to load heritages:', error)
    list.value = [] // 发生错误时重置为空数组
  } finally {
    loading.value = false
  }
}

const exportData = () => {
  if (list.value.length === 0) return
  // 打开弹窗前默认全选
  selectedExportFields.value = EXPORT_FIELDS.map(f => f.key)
  exportDialogVisible.value = true
}

const confirmExport = () => {
  if (selectedExportFields.value.length === 0) {
    ElMessage.warning('请至少选择一个字段')
    return
  }

  // 提取需要导出的字段并进行格式化
  const data = list.value.map(item => {
    const row = {}
    
    if (selectedExportFields.value.includes('heritageName')) row['遗产名称'] = item.heritageName
    if (selectedExportFields.value.includes('heritageType')) row['类型'] = getTypeName(item.heritageType)
    if (selectedExportFields.value.includes('address')) row['地址'] = item.address
    if (selectedExportFields.value.includes('protectionLevel')) row['保护等级'] = item.protectionLevel || '未分级'
    if (selectedExportFields.value.includes('introduction')) row['简介'] = item.introduction
    if (selectedExportFields.value.includes('status')) row['状态'] = item.status === 'normal' ? '正常' : (item.status === 'protected' ? '重点保护' : '受损')
    if (selectedExportFields.value.includes('longitude')) row['经度'] = item.longitude
    if (selectedExportFields.value.includes('latitude')) row['纬度'] = item.latitude
    
    return row
  })
  
  const ws = XLSX.utils.json_to_sheet(data)
  const wb = XLSX.utils.book_new()
  XLSX.utils.book_append_sheet(wb, ws, '文化遗产名录')
  XLSX.writeFile(wb, '文化遗产名录.xlsx')
  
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
  margin-bottom: 30px;
  text-align: center;
}
.filter-bar {
  margin-top: 20px;
}
.heritage-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(240px, 1fr)); /* 减小最小宽度，使排列更紧凑 */
  gap: 20px;
}
.heritage-card {
  cursor: pointer;
  transition: transform 0.2s;
  border: none; /* 移除默认边框，使用阴影 */
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.05);
}
.heritage-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 16px 0 rgba(0, 0, 0, 0.1);
}
.image-wrapper {
  height: 150px; /* 减小图片高度 */
  overflow: hidden;
  background: #f5f7fa;
  position: relative;
}
.image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s;
}
.heritage-card:hover .image {
  transform: scale(1.05);
}
.placeholder {
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #909399;
  font-size: 12px;
}
.info-wrapper {
  padding: 12px;
}
.card-title {
  margin: 0 0 8px 0;
  font-size: 16px;
  font-weight: 600;
  color: #303133;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.card-meta {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.address {
  font-size: 12px;
  color: #909399;
  display: flex;
  align-items: center;
  gap: 4px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  max-width: 120px;
}
.type-tag {
  border: none;
  font-weight: normal; /* 调整标签字体权重 */
}
</style>
