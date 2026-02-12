<template>
  <div class="admin-page">
    <div class="page-header">
      <h2>遗产信息管理</h2>
      <div>
        <el-button type="warning" @click="openStatsDialog">数据统计</el-button>
        <el-button @click="$router.push('/admin')">返回仪表盘</el-button>
        <el-button type="primary" @click="openDialog()">新增遗产</el-button>
      </div>
    </div>

    <!-- 搜索栏 -->
    <div class="filter-box">
      <el-input v-model="search" placeholder="搜索遗产名称..." style="width: 300px" @keyup.enter="loadData" />
      <el-button @click="loadData">搜索</el-button>
    </div>

    <!-- 数据表格 -->
    <el-table :data="tableData" border v-loading="loading">
      <el-table-column label="图片" width="100">
        <template #default="scope">
          <el-image
            v-if="scope.row.medias && scope.row.medias.length > 0"
            style="width: 60px; height: 60px"
            :src="scope.row.medias[0].mediaUrl"
            :preview-src-list="scope.row.medias.map(m => m.mediaUrl)"
            fit="cover"
            preview-teleported
          />
          <div v-else style="width: 60px; height: 60px; background: #f5f7fa; display: flex; align-items: center; justify-content: center; color: #ccc;">
            暂无
          </div>
        </template>
      </el-table-column>
      <el-table-column prop="heritageName" label="名称" width="180" />
      <el-table-column prop="heritageType" label="类型" width="120">
        <template #default="scope">
          <el-tag v-if="scope.row.heritageType === 'building'">历史建筑</el-tag>
          <el-tag v-else-if="scope.row.heritageType === 'intangible'" type="success">非遗</el-tag>
          <el-tag v-else type="warning">老字号</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="address" label="地址" show-overflow-tooltip />
      <el-table-column prop="protectionLevel" label="保护等级" width="120" />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="scope">
          <el-tag :type="scope.row.status === 'normal' ? 'success' : 'danger'">
            {{ scope.row.status === 'normal' ? '正常' : scope.row.status }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="180" fixed="right">
        <template #default="scope">
          <el-button size="small" @click="openDialog(scope.row)">编辑</el-button>
          <el-button size="small" type="danger" @click="handleDelete(scope.row)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 编辑/新增弹窗 -->
    <el-dialog v-model="dialogVisible" :title="isEdit ? '编辑遗产' : '新增遗产'" width="700px">
      <el-form :model="form" label-width="100px" style="max-height: 500px; overflow-y: auto; padding-right: 10px;">
        <!-- 图片上传区域 (仅编辑模式下显示，因为上传需要依赖遗产ID) -->
        <el-form-item label="遗产图片" v-if="isEdit">
          <el-upload
            list-type="picture-card"
            :file-list="fileList"
            :http-request="uploadImage"
            :on-remove="handleRemoveImage"
          >
            <el-icon><Plus /></el-icon>
          </el-upload>
          <div class="el-upload__tip">支持 jpg/png 格式，建议上传高质量实景图</div>
        </el-form-item>
        <el-alert v-else title="请先创建遗产保存后，再编辑上传图片" type="info" show-icon :closable="false" style="margin-bottom: 20px" />

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="名称" required>
              <el-input v-model="form.heritageName" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="类型" required>
              <el-select v-model="form.heritageType">
                <el-option label="历史建筑" value="building" />
                <el-option label="非物质文化遗产" value="intangible" />
                <el-option label="老字号" value="store" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>

        <el-form-item label="保护等级">
          <el-input v-model="form.protectionLevel" placeholder="如：国家级" />
        </el-form-item>

        <el-form-item label="地址" required>
          <el-input v-model="form.address" />
        </el-form-item>

        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="经度">
              <el-input-number v-model="form.longitude" :precision="6" :step="0.000001" style="width: 100%" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="纬度">
              <el-input-number v-model="form.latitude" :precision="6" :step="0.000001" style="width: 100%" />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item label="简介">
          <el-input v-model="form.introduction" type="textarea" :rows="3" />
        </el-form-item>
        
        <el-form-item label="状态">
          <el-radio-group v-model="form.status">
            <el-radio label="normal">正常</el-radio>
            <el-radio label="protected">重点保护</el-radio>
            <el-radio label="damaged">受损</el-radio>
          </el-radio-group>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitForm">确定</el-button>
      </template>
    </el-dialog>
    <!-- 统计图表弹窗 -->
    <el-dialog v-model="statsVisible" title="遗产数据统计" width="900px" @opened="initCharts">
      <div class="charts-container">
        <div class="chart-row">
          <div class="chart-card">
            <h4>遗产类型分布</h4>
            <div ref="typeChartRef" class="chart-box"></div>
          </div>
          <div class="chart-card">
            <h4>保存状态分布</h4>
            <div ref="statusChartRef" class="chart-box"></div>
          </div>
        </div>
        <div class="chart-row">
          <div class="chart-card full-width">
            <h4>保护等级分布</h4>
            <div ref="levelChartRef" class="chart-box"></div>
          </div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, nextTick } from 'vue'
import request from '../utils/request'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import * as echarts from 'echarts'

const tableData = ref([])
const loading = ref(false)
const search = ref('')
const dialogVisible = ref(false)
const isEdit = ref(false)
const form = ref({})
const fileList = ref([])

// 统计相关
const statsVisible = ref(false)
const typeChartRef = ref(null)
const statusChartRef = ref(null)
const levelChartRef = ref(null)

// 打开统计弹窗
const openStatsDialog = () => {
  statsVisible.value = true
}

// 初始化图表
const initCharts = async () => {
  try {
    const res = await request.get('stats/heritage_distribution/')
    
    // 1. 类型分布 (饼图)
    const typeChart = echarts.init(typeChartRef.value)
    typeChart.setOption({
      tooltip: { trigger: 'item' },
      legend: { bottom: '5%', left: 'center' },
      series: [
        {
          name: '遗产类型',
          type: 'pie',
          radius: ['40%', '70%'],
          avoidLabelOverlap: false,
          itemStyle: { borderRadius: 10, borderColor: '#fff', borderWidth: 2 },
          label: { show: false, position: 'center' },
          emphasis: { label: { show: true, fontSize: 20, fontWeight: 'bold' } },
          data: res.type_dist
        }
      ]
    })

    // 2. 状态分布 (环形图)
    const statusChart = echarts.init(statusChartRef.value)
    statusChart.setOption({
      tooltip: { trigger: 'item' },
      legend: { top: '5%', left: 'center' },
      series: [
        {
          name: '保存状态',
          type: 'pie',
          radius: ['40%', '70%'],
          center: ['50%', '60%'],
          startAngle: 180,
          endAngle: 360,
          data: res.status_dist.map(item => ({
            ...item,
            itemStyle: { color: item.name === '正常' ? '#67C23A' : (item.name === '受损' ? '#F56C6C' : '#E6A23C') }
          }))
        }
      ]
    })

    // 3. 等级分布 (柱状图)
    const levelChart = echarts.init(levelChartRef.value)
    levelChart.setOption({
      tooltip: { trigger: 'axis', axisPointer: { type: 'shadow' } },
      grid: { left: '3%', right: '4%', bottom: '3%', containLabel: true },
      xAxis: { type: 'category', data: res.level_dist.map(i => i.name) },
      yAxis: { type: 'value' },
      series: [
        {
          data: res.level_dist.map(i => i.value),
          type: 'bar',
          showBackground: true,
          backgroundStyle: { color: 'rgba(180, 180, 180, 0.2)' },
          itemStyle: { color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [{ offset: 0, color: '#83bff6' }, { offset: 0.5, color: '#188df0' }, { offset: 1, color: '#188df0' }]) }
        }
      ]
    })

  } catch (e) {
    ElMessage.error('获取统计数据失败')
  }
}

// 加载数据
const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('heritages/', { params: { search: search.value } })
    // 兼容后端直接返回列表或分页对象的情况
    tableData.value = Array.isArray(res) ? res : (res.results || [])
  } finally {
    loading.value = false
  }
}

// 打开弹窗
const openDialog = (row) => {
  if (row) {
    isEdit.value = true
    form.value = { ...row }
    // 初始化图片列表
    fileList.value = (row.medias || []).map(m => ({
      name: m.mediaUrl.split('/').pop(),
      url: m.mediaUrl,
      id: m.mediaId
    }))
  } else {
    isEdit.value = false
    form.value = {
      heritageName: '',
      heritageType: 'intangible',
      address: '',
      longitude: 120.0,
      latitude: 30.0,
      protectionLevel: '',
      introduction: '',
      status: 'normal'
    }
    fileList.value = []
  }
  dialogVisible.value = true
}

// 上传图片
const uploadImage = async (options) => {
  const formData = new FormData()
  formData.append('file', options.file)
  formData.append('heritage', form.value.heritageId)
  formData.append('mediaType', 'image')
  
  try {
    const res = await request.post('medias/', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    })
    ElMessage.success('上传成功')
    // 将新图片添加到列表
    fileList.value.push({
      name: res.mediaUrl.split('/').pop(),
      url: res.mediaUrl,
      id: res.mediaId
    })
  } catch (e) {
    ElMessage.error('上传失败')
    // 从列表中移除失败的文件
    const idx = fileList.value.indexOf(options.file)
    if (idx !== -1) fileList.value.splice(idx, 1)
  }
}

// 移除图片
const handleRemoveImage = async (file) => {
  if (!file.id) return // 还没上传成功的
  try {
    await request.delete(`medias/${file.id}/`)
    ElMessage.success('删除成功')
  } catch (e) {
    ElMessage.error('删除失败')
  }
}

// 提交表单
const submitForm = async () => {
  try {
    if (isEdit.value) {
      await request.put(`heritages/${form.value.heritageId}/`, form.value)
      ElMessage.success('更新成功')
    } else {
      const res = await request.post('heritages/', form.value)
      ElMessage.success('创建成功')
      // 如果需要上传图片，可以在这里引导用户或自动打开编辑模式
    }
    dialogVisible.value = false
    loadData()
  } catch (e) {
    //
  }
}

// 删除
const handleDelete = (row) => {
  ElMessageBox.confirm('确定要删除该遗产吗？', '警告', { type: 'warning' })
    .then(async () => {
      await request.delete(`heritages/${row.heritageId}/`)
      ElMessage.success('删除成功')
      loadData()
    })
}

onMounted(loadData)
</script>

<style scoped>
.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
.filter-box {
  margin-bottom: 20px;
}

/* 统计图表样式 */
.charts-container {
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.chart-row {
  display: flex;
  gap: 20px;
}
.chart-card {
  flex: 1;
  background: #f8f9fa;
  border-radius: 8px;
  padding: 15px;
  box-shadow: 0 2px 12px 0 rgba(0,0,0,0.05);
}
.chart-card.full-width {
  width: 100%;
}
.chart-card h4 {
  margin: 0 0 15px 0;
  text-align: center;
  color: #606266;
}
.chart-box {
  height: 300px;
  width: 100%;
}
</style>