<template>
  <view class="tree-node">
    <view class="tree-label" @click="handleClick">
      <uni-icons v-if="node.children" type="arrowdown" size="18" color="#409eff" :style="{transform: node.open ? 'rotate(90deg)' : 'rotate(0deg)', transition: 'transform .2s'}" />
      <text>{{ node.name }}</text>
    <text v-if="node.children && node.children.length > 0" class="node-count">({{ node.children.length }})</text>
    </view>
    <view v-if="node.open && node.children" class="tree-children">
      <template v-for="child in node.children" :key="child.name">
        <TreeNode :node="child" :parentMap="parentMap" @nodeClick="$emit('nodeClick', $event)" />
      </template>
    </view>
    <view v-if="!node.children" class="leaf">
      <text class="leaf-bullet">•</text>
      <text>{{ node.name }}</text>
    </view>
  </view>
</template>

<script setup>
import { defineProps, defineEmits } from 'vue'
const props = defineProps({
  node: Object,
  parentMap: Object
})
const emit = defineEmits(['nodeClick'])
function handleClick() {
  emit('nodeClick', props.node)
}
</script>

<style scoped>
.tree-node { margin-left: 0; }
.tree-label {
  display: flex;
  align-items: center;
  gap: 10rpx;
  padding: 18rpx 10rpx;
  border-radius: 12rpx;
  font-size: 32rpx;
  color: #333;
}
.tree-label:active { background: #f6f9ff; }
.node-count { margin-left: 8rpx; font-size: 24rpx; color: #8c8c8c; }
.tree-children {
  margin-left: 36rpx;
  border-left: 3rpx solid #e0eaff;
  padding-left: 18rpx;
}
.leaf {
  display: flex;
  align-items: center;
  gap: 10rpx;
  color: #1a7bff;
  font-size: 20rpx;
  background: #f4f9ff;
  border-radius: 10rpx;
  margin: 6rpx 0;
  padding: 12rpx 12rpx 12rpx 12rpx;
  margin-left: 48rpx;
}
.leaf-bullet { color: #a3c8ff; }
</style>
