<template>
  <div>
    <h2>后台管理</h2>
    <el-row :gutter="20" class="stats-row">
      <el-col :span="8">
        <el-card class="stat-card" shadow="hover" @click="$router.push('/admin/heritages')">
          <div class="stat-content">
            <div class="stat-title">遗产总数</div>
            <div class="stat-num">{{ stats.total_heritages }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="stat-card" shadow="hover" @click="$router.push('/admin/users')">
          <div class="stat-content">
            <div class="stat-title">用户总数</div>
            <div class="stat-num">{{ stats.total_users }}</div>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="stat-card" shadow="hover" @click="$router.push('/admin/inheritors')">
          <div class="stat-content">
            <div class="stat-title">传承人总数</div>
            <!-- 后端 StatsView 还没返回 total_inheritors，暂时用 total_users 占位或请求新接口 -->
            <!-- 建议稍后修改后端 StatsView -->
            <div class="stat-num">{{ stats.total_users }}</div> 
          </div>
        </el-card>
      </el-col>
    </el-row>

    <h3>待审核传承人</h3>
    <el-table :data="pendingInheritors">
      <el-table-column prop="user_info.username" label="用户" />
      <el-table-column prop="skill" label="技艺" />
      <el-table-column label="操作">
        <template #default="scope">
          <el-button size="small" type="success" @click="audit(scope.row.inheritorId, 'passed')">通过</el-button>
          <el-button size="small" type="danger" @click="audit(scope.row.inheritorId, 'rejected')">驳回</el-button>
        </template>
      </el-table-column>
    </el-table>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../utils/request'
import { ElMessage } from 'element-plus'

// 统计数据
const stats = ref({})
// 待审核传承人列表
const pendingInheritors = ref([])

// 加载仪表盘统计数据 (遗产数、用户数、互动数)
const loadStats = async () => {
  stats.value = await request.get('stats/dashboard/')
}

// 加载待审核列表
const loadPending = async () => {
  // 获取所有传承人数据
  const res = await request.get('inheritors/')
  // 后端已经根据权限筛选了数据：
  // 1. 如果是管理员，返回所有记录（包括 pending, passed, rejected）
  // 2. 如果是普通用户，只返回自己或已通过的记录
  
  // 所以这里我们需要更精确地过滤：
  // 仅显示 auditStatus 为 'pending' 的记录
  // 兼容后端分页返回结构 (res.results) 或直接列表 (res)
  const list = res.results || res
  pendingInheritors.value = list.filter(i => i.auditStatus === 'pending')
}

// 审核操作
// id: 传承人记录ID
// status: 'passed' (通过) 或 'rejected' (驳回)
const audit = async (id, status) => {
  await request.post(`inheritors/${id}/audit/`, { status })
  ElMessage.success('操作成功')
  // 操作完成后刷新列表
  loadPending()
}

// 页面加载时初始化数据
onMounted(() => {
  loadStats()
  loadPending()
})
</script>

<style scoped>
.stats-row {
  margin-bottom: 30px;
}
.stat-card {
  cursor: pointer;
  transition: transform 0.2s;
  text-align: center;
}
.stat-card:hover {
  transform: translateY(-5px);
}
.stat-title {
  font-size: 16px;
  color: #909399;
  margin-bottom: 10px;
}
.stat-num {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
}
</style>