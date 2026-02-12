<template>
  <div class="heritage-detail" v-if="detail">
    <!-- 顶部导航栏 -->
    <div class="header-bar">
      <el-button @click="$router.back()" icon="Back" plain>返回</el-button>
    </div>

    <!-- 媒体展示区 (轮播图) -->
    <div class="media-section" v-if="detail.medias && detail.medias.length > 0">
      <el-carousel trigger="click" height="400px">
        <el-carousel-item v-for="item in detail.medias" :key="item.mediaId">
          <img :src="item.mediaUrl" class="carousel-image" />
        </el-carousel-item>
      </el-carousel>
    </div>
    
    <div class="info-section">
      <h1>{{ detail.heritageName }}</h1>
      <el-tag>{{ getTypeName(detail.heritageType) }}</el-tag>
      <div class="meta-info">
        <p><el-icon><Location /></el-icon> {{ detail.address }}</p>
        <p v-if="detail.protectionLevel">保护等级: {{ detail.protectionLevel }}</p>
      </div>
      
      <div class="introduction">
        <h3>简介</h3>
        <p>{{ detail.introduction }}</p>
      </div>

      <!-- 互动按钮 -->
      <div class="interaction-bar">
        <el-button 
          :type="hasCollected ? 'warning' : 'default'" 
          :icon="Star" 
          @click="handleInteraction('collect')"
        >
          {{ hasCollected ? '已收藏' : '收藏' }}
        </el-button>
        <el-button 
          :type="hasCheckedIn ? 'success' : 'default'" 
          :icon="Location" 
          @click="handleInteraction('checkin')"
        >
          {{ hasCheckedIn ? '已打卡' : '打卡' }}
        </el-button>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRoute } from 'vue-router'
import request from '../utils/request'
import { Star, Location, Back } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

const route = useRoute()
const detail = ref(null)
const myInteractions = ref([])

const hasCollected = computed(() => {
  return myInteractions.value.some(i => i.heritage.heritageId === detail.value?.heritageId && i.interactionType === 'collect')
})

const hasCheckedIn = computed(() => {
  return myInteractions.value.some(i => i.heritage.heritageId === detail.value?.heritageId && i.interactionType === 'checkin')
})

const getTypeName = (type) => {
  const map = { building: '历史建筑', intangible: '非物质文化遗产', store: '老字号' }
  return map[type] || type
}

const loadDetail = async () => {
  try {
    const [detailRes, interactionsRes] = await Promise.all([
      request.get(`heritages/${route.params.id}/`),
      request.get('interactions/my_interactions/')
    ])
    detail.value = detailRes
    myInteractions.value = Array.isArray(interactionsRes) ? interactionsRes : (interactionsRes.results || [])
  } catch (e) {
    //
  }
}

const handleInteraction = async (type) => {
  try {
    const res = await request.post('interactions/', {
      heritage_id: detail.value.heritageId,
      interactionType: type
    })
    
    // 如果返回状态是 deleted，说明是取消操作
    if (res.status === 'deleted') {
      ElMessage.success('已取消')
    } else {
      ElMessage.success('操作成功')
    }
    
    // 重新加载互动状态
    const interactionsRes = await request.get('interactions/my_interactions/')
    myInteractions.value = Array.isArray(interactionsRes) ? interactionsRes : (interactionsRes.results || [])
  } catch (e) {
    // 错误处理由 request 拦截器统一处理
  }
}

onMounted(loadDetail)
</script>

<style scoped>
.heritage-detail {
  max-width: 1000px;
  margin: 0 auto;
  padding: 20px;
}
.header-bar {
  margin-bottom: 20px;
}
.carousel-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.info-section {
  margin-top: 30px;
  background: white;
  padding: 30px;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.1);
}
.meta-info {
  margin: 20px 0;
  color: #666;
  line-height: 1.8;
}
.introduction {
  margin-bottom: 30px;
  line-height: 1.8;
}
.interaction-bar {
  display: flex;
  gap: 15px;
}
</style>
