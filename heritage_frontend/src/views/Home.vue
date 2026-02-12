<template>
  <div class="home">
    <!-- 顶部轮播图 -->
    <el-carousel height="400px" class="hero-carousel">
      <el-carousel-item v-for="item in carouselItems" :key="item.id">
        <div class="carousel-content" :style="{ backgroundImage: `url(${item.image})` }">
          <div class="carousel-text">
            <h2>{{ item.title }}</h2>
            <p>{{ item.subtitle }}</p>
          </div>
        </div>
      </el-carousel-item>
    </el-carousel>

    <!-- 快捷入口 -->
    <div class="entry-section">
      <el-row :gutter="40" justify="center">
        <el-col :span="10">
          <div class="entry-card heritage-entry" @click="$router.push('/heritages')">
            <div class="mask"></div>
            <div class="entry-content">
              <h3>文化遗产查阅</h3>
              <p>浏览历史建筑、非遗技艺与老字号</p>
            </div>
          </div>
        </el-col>
        <el-col :span="10">
          <div class="entry-card inheritor-entry" @click="$router.push('/inheritors')">
            <div class="mask"></div>
            <div class="entry-content">
              <h3>传承人风采</h3>
              <p>走近非遗传承人，感受匠心精神</p>
            </div>
          </div>
        </el-col>
      </el-row>
    </div>

    <!-- 数据概览 (已移动到下方) -->
    <div class="stats-section">
      <el-row :gutter="20">
        <el-col :span="8">
          <div class="stat-card">
            <div class="stat-icon building">
              <el-icon><School /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.total_heritages || 0 }}</div>
              <div class="stat-label">收录文化遗产</div>
            </div>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="stat-card">
            <div class="stat-icon user">
              <el-icon><UserFilled /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.total_inheritors || 0 }}</div>
              <div class="stat-label">入驻传承人</div>
            </div>
          </div>
        </el-col>
        <el-col :span="8">
          <div class="stat-card">
            <div class="stat-icon view">
              <el-icon><View /></el-icon>
            </div>
            <div class="stat-info">
              <div class="stat-value">{{ stats.total_users || 0 }}</div>
              <div class="stat-label">用户总数</div>
            </div>
          </div>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '../utils/request'
import { School, UserFilled, View } from '@element-plus/icons-vue'

const stats = ref({})
const carouselItems = [
  { id: 1, title: '守护历史记忆', subtitle: '探寻城市深处的文化根脉', image: '/carousel1.jpg' },
  { id: 2, title: '传承非遗技艺', subtitle: '让古老智慧焕发新生', image: '/carousel2.jpg' },
  { id: 3, title: '品味百年老店', subtitle: '感受时光沉淀的独特韵味', image: '/carousel3.jpg' }
]

const loadStats = async () => {
  try {
    const res = await request.get('stats/dashboard/')
    stats.value = res
  } catch (error) {
    console.error('Failed to load stats:', error)
  }
}

onMounted(() => {
  loadStats()
})
</script>

<style scoped>
.home {
  max-width: 1200px;
  margin: 0 auto;
  padding-bottom: 40px;
}

/* 轮播图样式 */
.hero-carousel {
  margin-bottom: 60px; /* 增加底部间距 */
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 4px 20px rgba(0,0,0,0.1);
}
.carousel-content {
  height: 100%;
  background-size: cover;
  background-position: center;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}
.carousel-content::before {
  content: '';
  position: absolute;
  top: 0; left: 0; right: 0; bottom: 0;
  background: rgba(0,0,0,0.3);
}
.carousel-text {
  position: relative;
  z-index: 1;
  text-align: center;
  color: white;
}
.carousel-text h2 {
  font-size: 48px;
  margin-bottom: 10px;
  text-shadow: 0 2px 4px rgba(0,0,0,0.5);
  letter-spacing: 4px;
}
.carousel-text p {
  font-size: 20px;
  font-weight: 300;
  letter-spacing: 2px;
}

/* 入口卡片优化 */
.entry-section {
  margin-bottom: 60px;
}
.entry-card {
  height: 240px;
  border-radius: 16px;
  position: relative;
  overflow: hidden;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  color: white;
  background-size: cover;
  background-position: center;
  box-shadow: 0 10px 30px rgba(0, 0, 0, 0.15);
  transition: all 0.4s;
}
.heritage-entry { background-image: url('/piying.jpg'); }
.inheritor-entry { background-image: url('/piying_inheritance.jpg'); }
.mask {
  position: absolute;
  top: 0; left: 0; width: 100%; height: 100%;
  background: rgba(0, 0, 0, 0.4);
  transition: background 0.3s;
}
.entry-card:hover .mask { background: rgba(0, 0, 0, 0.2); }
.entry-card:hover { transform: translateY(-5px); box-shadow: 0 20px 40px rgba(0, 0, 0, 0.25); }
.entry-content { position: relative; z-index: 1; }
.entry-content h3 { font-size: 32px; margin-bottom: 10px; text-shadow: 0 2px 4px rgba(0,0,0,0.5); }
.entry-content p { font-size: 16px; margin-bottom: 20px; opacity: 0.9; }
.entry-btn { padding: 10px 30px; font-weight: bold; }

/* 数据统计卡片 */
.stats-section {
  margin-bottom: 50px;
}
.stat-card {
  background: white;
  border-radius: 12px;
  padding: 24px;
  display: flex;
  align-items: center;
  gap: 20px;
  box-shadow: 0 4px 12px rgba(0,0,0,0.05);
  transition: transform 0.3s;
}
.stat-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 8px 24px rgba(0,0,0,0.1);
}
.stat-icon {
  width: 60px;
  height: 60px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 28px;
}
.stat-icon.building { background: #e6f7ff; color: #409eff; }
.stat-icon.user { background: #f6ffed; color: #67c23a; }
.stat-icon.view { background: #fff7e6; color: #fa8c16; }
.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
  line-height: 1.2;
}
.stat-label {
  color: #909399;
  font-size: 14px;
}
</style>