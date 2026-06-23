<template>
  <view class="category-tree">
    <template v-for="(node, idx) in currentTree" :key="node.name">
      <TreeNode :node="node" :parentMap="parentMap" @nodeClick="onNodeClick" />
    </template>
  </view>
</template>

<script setup>
import { defineProps, defineEmits } from 'vue'
import TreeNode from './TreeNode.vue'
const props = defineProps({
  currentTree: Array,
  parentMap: Object
})
const emit = defineEmits(['nodeClick'])
function onNodeClick(node) {
  emit('nodeClick', node)
}
</script>

<style scoped>
.category-tree {
  margin: 8rpx 24rpx 24rpx 24rpx;
  background: #fff;
  border-radius: 20rpx;
  box-shadow: 0 8rpx 28rpx rgba(0, 0, 0, 0.06);
  padding: 16rpx 20rpx;
}
</style>
