<template>
  <div class="map-page">
    <div id="container"></div>
    
    <!-- 搜索框 -->
    <div class="search-box">
      <el-autocomplete
        v-model="searchKeyword"
        :fetch-suggestions="querySearch"
        placeholder="搜索文化遗产..."
        :trigger-on-focus="false"
        @select="handleSelect"
        style="width: 300px"
      >
        <template #default="{ item }">
          <div class="search-item">
            <span class="name">{{ item.heritageName }}</span>
            <span class="type">{{ item.heritageType === 'building' ? '历史建筑' : (item.heritageType === 'intangible' ? '非遗' : '老字号') }}</span>
          </div>
        </template>
        <template #append>
          <el-button icon="Search" />
        </template>
      </el-autocomplete>
    </div>

    <!-- 定位按钮 -->
    <div class="location-btn" @click="locateUser">
      <el-icon><Aim /></el-icon>
    </div>
  </div>
</template>

<script setup>
import { onMounted, onUnmounted, shallowRef, ref } from 'vue'
import AMapLoader from '@amap/amap-jsapi-loader'
import request from '../utils/request'
import { useRouter } from 'vue-router'
import { Search, Aim } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'

// 地图实例对象 (使用 shallowRef 提高性能，避免深度监听地图内部属性)
const map = shallowRef(null)
const router = useRouter()
const searchKeyword = ref('')
const heritageList = ref([])

// 组件挂载时执行
onMounted(() => {
  // 1. 设置高德地图安全密钥 (必须在加载 loader 之前)
  window._AMapSecurityConfig = {
    securityJsCode: 'd42d2127d2a995f2b4241fd8744f142e',
  }

  // 2. 加载高德地图 JS API
  AMapLoader.load({
    key: '09ee24f6de5c84771a34bc9f7558776e', // Web 端 Key
    version: '2.0',
    plugins: ['AMap.ToolBar', 'AMap.Scale', 'AMap.Marker', 'AMap.Geolocation'], // 需要使用的插件列表
  })
    .then((AMap) => {
      // 3. 初始化地图对象
      map.value = new AMap.Map('container', {
        viewMode: '3D', // 开启 3D 模式
        zoom: 11, // 初始缩放级别
        center: [120.15507, 30.274085], // 初始中心点 (杭州)
      })

      // 4. 加载并标记遗产数据
      loadHeritages(AMap)
      
      // 5. 自动定位
      locateUser(AMap)
    })
    .catch((e) => {
      console.log('地图加载失败', e)
    })
})

// 从后端获取遗产数据并在地图上打点
const loadHeritages = async (AMap) => {
  try {
    const res = await request.get('heritages/')
    const list = Array.isArray(res) ? res : (res.results || [])
    heritageList.value = list // 保存列表供搜索使用
    
    list.forEach(item => {
      // 创建自定义古风标记内容
      const content = `
        <div class="gufeng-marker">
          <div class="marker-text">${item.heritageName}</div>
          <div class="marker-arrow"></div>
        </div>
      `
      
      // 创建标记点
      const marker = new AMap.Marker({
        position: new AMap.LngLat(item.longitude, item.latitude),
        content: content,
        offset: new AMap.Pixel(-10, -30), // 调整偏移量以对准坐标点
        title: item.heritageName,
        extData: { id: item.heritageId } // 绑定额外数据
      })
      
      // 绑定点击事件：点击标记跳转到详情页
      marker.on('click', () => {
        router.push(`/heritage/${item.heritageId}`)
      })
      
      // 将标记添加到地图
      map.value.add(marker)
    })
  } catch (error) {
    console.error('Failed to load heritages', error)
  }
}

// 自动定位
const locateUser = (AMapInstance) => {
  // 如果没有传入 AMap 实例，尝试从全局获取（用于按钮点击）
  const AMap = AMapInstance || window.AMap
  if (!map.value || !AMap) return

  const geolocation = new AMap.Geolocation({
    enableHighAccuracy: true, // 是否使用高精度定位，默认:true
    timeout: 10000,          // 超过10秒后停止定位，默认：5s
    showButton: false,       // 隐藏原生定位按钮
    zoomToAccuracy: true,   // 定位成功后是否自动调整地图视野到定位点
  })

  geolocation.getCurrentPosition((status, result) => {
    if(status === 'complete'){
      map.value.setZoomAndCenter(16, result.position)
      ElMessage.success('定位成功')
    } else {
      ElMessage.warning('定位失败，请检查浏览器权限')
    }
  })
}

// 搜索建议
const querySearch = (queryString, cb) => {
  const results = queryString
    ? heritageList.value.filter(createFilter(queryString))
    : heritageList.value
  cb(results)
}

const createFilter = (queryString) => {
  return (item) => {
    return (item.heritageName.toLowerCase().indexOf(queryString.toLowerCase()) !== -1)
  }
}

// 选中搜索结果
const handleSelect = (item) => {
  if (map.value && item.longitude && item.latitude) {
    // 平滑移动到目标位置并放大
    map.value.setZoomAndCenter(16, [item.longitude, item.latitude])
    ElMessage.success(`已定位到：${item.heritageName}`)
  }
}

// 组件卸载时销毁地图实例，防止内存泄漏
onUnmounted(() => {
  map.value?.destroy()
})
</script>

<style>
/* 古风标记样式 - 全局样式以确保被地图 API 正确渲染 */
.gufeng-marker {
  position: relative;
  background-color: #f4e4c3; /* 米黄色宣纸背景 */
  border: 2px solid #5d4037; /* 深褐色边框 */
  border-radius: 4px;
  padding: 4px 8px;
  box-shadow: 2px 2px 5px rgba(0, 0, 0, 0.3);
  font-family: "Kaiti", "STKaiti", "SimKai", serif; /* 楷体 */
  font-weight: bold;
  color: #5d4037;
  white-space: nowrap;
  font-size: 14px;
  text-align: center;
  /* 纹理效果 */
  background-image: linear-gradient(rgba(255,255,255,0.5) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(255,255,255,0.5) 1px, transparent 1px);
  background-size: 20px 20px;
}

/* 下方的小三角箭头 */
.marker-arrow {
  position: absolute;
  bottom: -6px;
  left: 50%;
  transform: translateX(-50%) rotate(45deg);
  width: 10px;
  height: 10px;
  background-color: #f4e4c3;
  border-bottom: 2px solid #5d4037;
  border-right: 2px solid #5d4037;
}
</style>

<style scoped>
.map-page {
  position: relative;
  width: 100%;
  height: 80vh;
}
#container {
  width: 100%;
  height: 100%;
}
.search-box {
  position: absolute;
  top: 20px;
  left: 20px;
  z-index: 100;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
}
.search-item {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.search-item .name {
  font-weight: bold;
}
.search-item .type {
  font-size: 12px;
  color: #909399;
}
.location-btn {
  position: absolute;
  bottom: 30px;
  right: 30px;
  width: 40px;
  height: 40px;
  background: white;
  border-radius: 4px;
  box-shadow: 0 2px 6px rgba(0,0,0,0.2);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  z-index: 100;
  color: #606266;
  font-size: 20px;
}
.location-btn:hover {
  color: #409eff;
  background: #f5f7fa;
}
</style>
