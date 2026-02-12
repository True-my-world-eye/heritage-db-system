<template>
  <div class="admin-page">
    <div class="page-header">
      <h2>传承人申请审核</h2>
      <el-button @click="$router.push('/admin')">返回仪表盘</el-button>
    </div>

    <el-tabs v-model="activeTab" @tab-click="loadData">
      <el-tab-pane label="待审核" name="pending" />
      <el-tab-pane label="已通过" name="passed" />
      <el-tab-pane label="已驳回" name="rejected" />
    </el-tabs>

    <el-table :data="tableData" border v-loading="loading" style="margin-top: 20px">
      <el-table-column prop="user_info.username" label="申请用户" width="150" />
      <el-table-column label="关联遗产" width="180">
         <template #default="scope">
           {{ scope.row.heritage?.heritageName || '未关联' }}
         </template>
      </el-table-column>
      <el-table-column prop="skill" label="擅长技艺" width="150" />
      <el-table-column prop="contact" label="联系方式" width="150" />
      <el-table-column prop="experienceYears" label="从业年限" width="100" />
      <el-table-column prop="inheritance_story" label="传承故事" show-overflow-tooltip />
      <el-table-column label="操作" width="250">
        <template #default="scope">
          <el-button size="small" type="primary" @click="handleEdit(scope.row)">编辑</el-button>
          <template v-if="activeTab === 'pending'">
            <el-button size="small" type="success" @click="handleAudit(scope.row, 'passed')">通过</el-button>
            <el-button size="small" type="danger" @click="handleAudit(scope.row, 'rejected')">驳回</el-button>
          </template>
        </template>
      </el-table-column>
    </el-table>

    <!-- 编辑弹窗 -->
    <el-dialog v-model="editDialogVisible" title="编辑传承信息" width="500px">
      <el-form :model="editForm" label-width="100px">
        <el-form-item label="关联遗产">
          <el-select 
            v-model="editForm.heritage_id" 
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
        <el-form-item label="擅长技艺">
          <el-input v-model="editForm.skill" />
        </el-form-item>
        <el-form-item label="从业年限">
          <el-input-number v-model="editForm.experienceYears" :min="0" />
        </el-form-item>
        <el-form-item label="传承故事">
          <el-input v-model="editForm.inheritance_story" type="textarea" :rows="3" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="editDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitEdit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../utils/request'
import { ElMessage } from 'element-plus'

const activeTab = ref('pending')
const tableData = ref([])
const loading = ref(false)
const allData = ref([]) // 暂存所有数据

// 编辑相关
const editDialogVisible = ref(false)
const editForm = ref({})
const heritageOptions = ref([])
const heritageLoading = ref(false)

const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('inheritors/')
    const list = res.results || res
    allData.value = list
    // 前端过滤显示
    tableData.value = list.filter(i => i.auditStatus === activeTab.value)
  } finally {
    loading.value = false
  }
}

const handleAudit = async (row, status) => {
  try {
    await request.post(`inheritors/${row.inheritorId}/audit/`, { status })
    ElMessage.success('操作成功')
    loadData()
  } catch (e) {
    //
  }
}

// 打开编辑
const handleEdit = (row) => {
  editForm.value = {
    inheritorId: row.inheritorId,
    // 如果有关联遗产，取其ID，否则为空
    heritage_id: row.heritage ? row.heritage.heritageId : null,
    skill: row.skill,
    experienceYears: row.experienceYears,
    inheritance_story: row.inheritance_story
  }
  // 预加载当前选中的遗产（如果有）
  if (row.heritage) {
    heritageOptions.value = [row.heritage]
  } else {
    heritageOptions.value = []
  }
  editDialogVisible.value = true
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

// 提交编辑
const submitEdit = async () => {
  try {
    await request.patch(`inheritors/${editForm.value.inheritorId}/`, {
      heritage_id: editForm.value.heritage_id,
      skill: editForm.value.skill,
      experienceYears: editForm.value.experienceYears,
      inheritance_story: editForm.value.inheritance_story
    })
    ElMessage.success('修改成功')
    editDialogVisible.value = false
    loadData()
  } catch (e) {
    //
  }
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
</style>
