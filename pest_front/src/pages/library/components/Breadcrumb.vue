<template>
  <view class="breadcrumb">
    <template v-for="(crumb, idx) in breadcrumbs" :key="crumb.name">
      <text @click="onBreadcrumbClick(idx)" class="breadcrumb-item">{{ crumb.name }}</text>
      <text v-if="idx < breadcrumbs.length - 1" class="breadcrumb-sep">/</text>
    </template>
  </view>
</template>

<script setup>
import { defineProps, defineEmits } from 'vue'
const props = defineProps({
  breadcrumbs: Array
})
const emit = defineEmits(['breadcrumbClick'])
function onBreadcrumbClick(idx) {
  emit('breadcrumbClick', idx)
}
</script>

<style scoped>
.breadcrumb {
  display: flex;
  align-items: center;
  font-size: 26rpx;
  color: #42d392;
  margin: 16rpx 24rpx 8rpx 24rpx;
  gap: 12rpx; /* 统一的间隔 */
  flex-wrap: nowrap; /* 不换行，超出时横向滚动（如需换行可改回 wrap） */
}
.breadcrumb-item {
  cursor: pointer;
  color: #42d392;
  padding: 6rpx 8rpx; /* 保持合适的可点按区域 */
  border-radius: 12rpx;
  flex: 0 0 auto;
}
.breadcrumb-sep {
  color: #42d392;
  align-self: center;
  flex: 0 0 auto;
  line-height: 1;
}
.breadcrumb-item:active {
  background: #eaf3ff;
}
text {
  -webkit-tap-highlight-color: transparent;
  -webkit-user-select: none;
  -webkit-touch-callout: none;
  user-select: none;
  outline: none;
}
</style>
