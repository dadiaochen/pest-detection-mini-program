<template>
  <view class="user-detail-page">
    <CustomNavbar title="个人信息" color="#222" bgColor="#fff" showLeftIcon="true"/>

    <view class="profile-area">
      <view class="avatar-wrap">
        <image class="avatar" :src="avatarUrl" mode="aspectFill" />
        <button class="edit-avatar" @click="changeAvatar">更换</button>
      </view>

      <view class="basic-info">
        <view class="row name-row">
          <text class="label">昵称</text>
          <text class="value">{{ nickname }}</text>
        </view>
        <view class="row">
          <text class="label">性别</text>
          <text class="value">{{ gender }}</text>
        </view>
        <view class="row">
          <text class="label">地区</text>
          <text class="value">{{ region }}</text>
        </view>
        <view class="row">
          <text class="label">手机号</text>
          <text class="value">{{ phone }}</text>
        </view>
        <view class="row">
          <text class="label">注册时间</text>
          <text class="value">{{ joinedAt }}</text>
        </view>
      </view>
    </view>

    <view class="actions">
      <button class="btn-primary" @click="onEdit">编辑资料</button>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import CustomNavbar from '@/components/CustomNavbar.vue'

// 初始占位数据，后续可由接口替换
const avatarUrl = ref('/static/default-avatar.png')
const nickname = ref('未命名用户')
const gender = ref('未知')
const region = ref('未设置')
const phone = ref('未绑定')
const joinedAt = ref('2025-01-01')

function onEdit() {
  // 编辑页面还未实现，作为占位先提示
  uni.showToast({ title: '编辑功能未实现', icon: 'none' })
}

function changeAvatar() {
  uni.showToast({ title: '更换头像暂不支持', icon: 'none' })
}
</script>

<style scoped>
.user-detail-page {
  min-height: 100vh;
  background: #f7f8fa;
  padding-bottom: 32px;
}
.profile-area {
  background: #fff;
  margin: 32rpx 24rpx 0 24rpx;
  border-radius: 20rpx;
  padding: 32rpx;
  display: flex;
  flex-direction: row;
  align-items: flex-start;
  box-shadow: 0 2px 12px #eee;
}
.avatar-wrap {
  display: flex;
  flex-direction: column;
  align-items: center;
  width: 220rpx;
  margin-right: 24rpx;
}
.avatar {
  width: 160rpx;
  height: 160rpx;
  border-radius: 80rpx;
  background: #efefef;
}
.edit-avatar {
  margin-top: 8rpx;
  /* 缩小按钮但保持字体大小 */
  padding: 2rpx 18rpx; /* 更小的纵向 padding，略窄的横向 */
  min-width: 110rpx; /* 缩小宽度 */
  text-align: center;
  border-radius: 8rpx;
  background: #2DB296;
  color: #fff;
  font-size: 24rpx; /* 保持不变 */
}
.basic-info {
  flex: 1;
  display: flex;
  flex-direction: column;
}
.row {
  display: flex;
  flex-direction: row;
  align-items: center;
  padding: 8rpx 0;
  border-bottom: none;
}
.label {
  width: 160rpx;
  color: #888;
  font-size: 26rpx;
}
.value {
  color: #222;
  font-size: 28rpx;
}
.actions {
  margin: 28rpx 24rpx;
}
.btn-primary {
  width: 100%;
  background: #2DB296;
  color: #fff;
  padding: 16rpx 0;
  border-radius: 12rpx;
  font-size: 28rpx;
}

/* small responsive tweaks */
@media (max-width: 360px) {
  .avatar { width: 140rpx; height: 140rpx; }
}
</style>
