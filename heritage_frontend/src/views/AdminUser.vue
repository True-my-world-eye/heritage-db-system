<template>
  <div class="admin-page">
    <div class="page-header">
      <h2>用户信息管理</h2>
      <el-button @click="$router.push('/admin')">返回仪表盘</el-button>
    </div>

    <el-table :data="tableData" border v-loading="loading">
      <el-table-column prop="userId" label="ID" width="80" />
      <el-table-column label="头像" width="80">
        <template #default="scope">
          <el-avatar :src="scope.row.userAvatar" :size="40" />
        </template>
      </el-table-column>
      <el-table-column prop="username" label="用户名" width="150" />
      <el-table-column prop="phone" label="手机号" width="150" />
      <el-table-column prop="email" label="邮箱" width="180" />
      <el-table-column prop="userRole" label="角色" width="120">
        <template #default="scope">
          <el-tag :type="getRoleType(scope.row.userRole)">{{ scope.row.userRole }}</el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="date_joined" label="注册时间" />
      <el-table-column label="操作" width="200">
        <template #default="scope">
          <el-button size="small" type="primary" @click="handleEdit(scope.row)">编辑</el-button>
          <el-button size="small" type="warning" @click="handleEditRole(scope.row)">角色</el-button>
          <el-button size="small" type="danger" @click="handleDelete(scope.row)" :disabled="scope.row.is_superuser">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 修改角色弹窗 -->
    <el-dialog v-model="roleDialogVisible" title="修改用户角色" width="400px">
      <el-form :model="roleForm">
        <el-form-item label="选择角色">
          <el-select v-model="roleForm.role">
            <el-option label="普通用户" value="user" />
            <el-option label="传承人" value="inheritor" />
            <el-option label="管理员" value="admin" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="roleDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="submitRole">确定</el-button>
      </template>
    </el-dialog>

    <!-- 编辑用户弹窗 -->
    <el-dialog v-model="editDialogVisible" title="编辑用户信息" width="500px">
      <el-form :model="editForm" label-width="80px">
        <el-form-item label="用户名">
          <el-input v-model="editForm.username" disabled />
        </el-form-item>
        <el-form-item label="手机号">
          <el-input v-model="editForm.phone" />
        </el-form-item>
        <el-form-item label="邮箱">
          <el-input v-model="editForm.email" />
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
import { ElMessage, ElMessageBox } from 'element-plus'

const tableData = ref([])
const loading = ref(false)

// 角色修改
const roleDialogVisible = ref(false)
const roleForm = ref({ userId: '', role: '' })

// 信息编辑
const editDialogVisible = ref(false)
const editForm = ref({})

const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get('users/')
    // 兼容分页和列表
    tableData.value = res.results || res
  } finally {
    loading.value = false
  }
}

const getRoleType = (role) => {
  const map = { admin: 'danger', inheritor: 'success', user: 'info' }
  return map[role] || ''
}

// 打开角色修改
const handleEditRole = (row) => {
  roleForm.value = { userId: row.userId, role: row.userRole }
  roleDialogVisible.value = true
}

// 提交角色修改
const submitRole = async () => {
  try {
    await request.post(`users/${roleForm.value.userId}/assign_role/`, { role: roleForm.value.role })
    ElMessage.success('角色修改成功')
    roleDialogVisible.value = false
    loadData()
  } catch (e) {
    //
  }
}

// 打开编辑
const handleEdit = (row) => {
  editForm.value = { ...row }
  editDialogVisible.value = true
}

// 提交编辑
const submitEdit = async () => {
  try {
    await request.patch(`users/${editForm.value.userId}/`, {
      phone: editForm.value.phone,
      email: editForm.value.email
    })
    ElMessage.success('信息更新成功')
    editDialogVisible.value = false
    loadData()
  } catch (e) {
    //
  }
}

const handleDelete = (row) => {
  ElMessageBox.confirm('确定要删除该用户吗？此操作不可恢复！', '警告', { type: 'error' })
    .then(async () => {
      await request.delete(`users/${row.userId}/`)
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
</style>
