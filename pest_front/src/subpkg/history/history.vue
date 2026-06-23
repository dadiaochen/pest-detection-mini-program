<template>
  <view class="history-page">
    <CustomNavbar title="识别记录" color="#222" bgColor="#fff" showLeftIcon="true"/>

    <view class="content">
      <view v-if="records.length === 0" class="empty">暂无识别记录</view>

      <view v-else class="list">
        <view class="item" v-for="item in records" :key="item.id" @click="openResult(item)">
          <image class="thumb" :src="item.imagePath || defaultImage" mode="aspectFill" />
          <view class="meta">
            <text class="pest-name">{{ item.detectedPest?.name || '未知害虫' }}</text>
            <text class="algorithm">算法：{{ item.algorithm }}</text>
            <text class="time">{{ formatDate(item.detectionTime) }}</text>
          </view>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import CustomNavbar from '@/components/CustomNavbar.vue'

// 默认缩略图
const defaultImage = '/static/default-pest.png'

/*
 模拟后端实体 DetectionResult：
 {
   id: Long,
   userId: Long,
   imagePath: String,
   detectionTime: LocalDateTime,
   algorithm: String,
   detectedPest: { id, name }
 }
*/

const records = ref([
  {
    id: 101,
    userId: 1,
    imagePath: '/static/default-pest.png',
    detectionTime: new Date().toISOString(),
    algorithm: 'ResNet50',
    detectedPest: { id: 11, name: '稻飞虱' }
  },
  {
    id: 102,
    userId: 1,
    imagePath: '/static/default-pest.png',
    detectionTime: new Date(Date.now() - 1000 * 60 * 60 * 24).toISOString(),
    algorithm: 'MobileNetV2',
    detectedPest: { id: 22, name: '蚜虫' }
  },
  {
    id: 103,
    userId: 1,
    imagePath: '',
    detectionTime: new Date(Date.now() - 1000 * 60 * 10).toISOString(),
    algorithm: 'CustomCNN',
    detectedPest: { id: 33, name: '玉米螟' }
  }
])

function formatDate(iso) {
  try {
    const d = new Date(iso)
    if (isNaN(d.getTime())) return iso
    // 本地化时间显示
    return d.toLocaleString()
  } catch (e) {
    return iso
  }
}

function openResult(item) {
  // 直接跳转到结果页，不传参数
  uni.navigateTo({ url: '/subpkg/result/result' })
}
</script>

<style scoped>
.history-page{
  min-height: 100vh;
  background: #f7f8fa;
}
.content{
  padding: 24rpx;
}
.empty{
  display: block;
  margin-top: 60rpx;
  text-align: center;
  color: #999;
  font-size: 28rpx;
}
.list{
  display: flex;
  flex-direction: column;
  gap: 20rpx;
}
.item{
  display: flex;
  flex-direction: row;
  background: #fff;
  padding: 20rpx;
  border-radius: 16rpx;
  align-items: center;
  box-shadow: 0 2px 8px rgba(0,0,0,0.04);
}
.thumb{
  width: 160rpx;
  height: 120rpx;
  border-radius: 8rpx;
  background: #f0f0f0;
  margin-right: 20rpx;
}
.meta{
  flex: 1;
  display: flex;
  flex-direction: column;
}
.pest-name{
  font-size: 32rpx;
  color: #222;
  font-weight: 600;
  margin-bottom: 8rpx;
}
.algorithm{
  font-size: 24rpx;
  color: #666;
  margin-bottom: 6rpx;
}
.time{
  font-size: 22rpx;
  color: #999;
}
</style>
