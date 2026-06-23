<template>
  <view :class="['custom-navbar', { 'custom-navbar--flat': props.flat }]" :style="navbarStyle">
    <view class="navbar-inner">
      <!-- 左侧图标或自定义插槽 -->
      <view v-if="props.showLeftIcon || $slots.left" class="navbar-left" @click="handleLeftClick">
        <slot name="left">
          <uni-icons type="left" :size="24" :color="props.color" class="left-icon"/>
        </slot>
      </view>

      <text class="navbar-title" :style="titleStyle">{{ title }}</text>

      <!-- 预留右侧插槽（可选） -->
      <slot name="right"></slot>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
const props = defineProps({
  title: {
    type: String,
    default: ''
  },
  color: {
    type: String,
    default: '#222'
  },
  bgColor: {
    type: String,
    default: '#fff'
  }
  ,
  flat: {
    type: Boolean,
    default: false
  }
  ,
  showLeftIcon: {
    type: Boolean,
    default: false
  }
})
const navbarStyle = ref('')
const titleStyle = ref('')
const emit = defineEmits(['left-click'])

function handleLeftClick() {
  uni.navigateBack({
    delta: 1
  })
}
onMounted(() => {
  let top = 0
  let bgColor = props.bgColor
  let color = props.color
  let info = {}
  if (uni.getWindowInfo) {
    info = uni.getWindowInfo()
    top = info.safeAreaInsets?.top || info.statusBarHeight || 0
  } else if (uni.getSystemInfoSync) {
    info = uni.getSystemInfoSync()
    top = info.safeAreaInsets?.top || info.statusBarHeight || 0
  }
  // 如果 flat 模式，移除底部阴影
  const boxShadow = props.flat ? '' : 'box-shadow: 0 2px 8px rgba(0,0,0,0.06);'
  navbarStyle.value = `padding-top: ${top}px; height: ${top + 44}px; background: ${bgColor}; ${boxShadow}`
  // 使用 CSS 居中（top:50% + transform）来保证标题垂直居中，脚本不再设置 top
  titleStyle.value = `color: ${color};`
})
</script>

<style scoped>
.custom-navbar {
  width: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  box-sizing: border-box;
  position: relative;
  z-index: 10;
}
.custom-navbar--flat {
  box-shadow: none !important;
}
.navbar-title {
  font-size: 36rpx;
  font-weight: bold;
  text-align: center;
  flex: 1;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.navbar-left {
  position: absolute;
  left: 24rpx;
  display: flex;
  align-items: center;
  top: 50%;
  transform: translateY(-50%);
}
.navbar-inner {
  height: 44px; /* 固定导航栏内部高度，title 和左侧按钮在此垂直居中 */
  display: flex;
  align-items: center;
  justify-content: center;
  width: 100%;
  box-sizing: border-box;
  position: relative;
}
.left-icon {
  font-size: 40rpx;
  line-height: 40rpx;
  user-select: none;
}
</style>
