<template>
  <view class="user-page">
  <!-- 自定义导航栏组件 -->
  <CustomNavbar title="我的" color="#222" bgColor="#fff" />

    <view class="profile-card" @click="goUserDetail">
      <image class="avatar" :src="avatarUrl" />
      <view class="profile-info">
      <text class="nickname">{{ nickname }}</text>
      <text class="uid">UID: {{ uid }}</text>
      </view>
    </view>

    <view class="section">
      <text class="section-title">常用功能</text>
      <view class="func-list">
        <view class="func-item" v-for="item in funcList" :key="item.name" @click="item.action()">
          <view class="icon-wrap">
              <uni-icons :type="item.icon" size="22" color="#2DB296" class="func-icon" />
          </view>
          <view class="func-main">
            <text class="func-name">{{ item.name }}</text>
          </view>
          <text class="chevron">›</text>
        </view>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import CustomNavbar from '@/components/CustomNavbar.vue'

const avatarUrl = ref('/static/default-avatar.png')
const nickname = ref('点击登录')
const uid = ref('')

const funcList = ref([
  { icon: 'search', name: '探索害虫', action: () => goIdentify() },
  { icon: 'scan', name: '历史记录', action: () => goHistory() },
  { icon: 'trash', name: '清除缓存', action: () => clearCache() },
  { icon: 'heart', name: '关于我们', action: () => goAbout() },
])

function goIdentify() {
  uni.switchTab({
    url: '/pages/identify/identify'
  })
}
function goHistory() {
  uni.navigateTo({
    url: '/subpkg/history/history'
  })
}
function goAbout() {
  uni.showToast({ title: '点了也不告诉你', icon: 'none' })
}
function clearCache() {
  uni.showModal({
    title: '清除缓存',
    content: '是否清除本地缓存（包括本地存储和已保存的临时文件）？',
    confirmText: '清除',
    cancelText: '取消',
    success: (res) => {
      if (res.confirm) {
        uni.showLoading({ title: '清理中...' })

        // 1) 清除本地 storage
        uni.clearStorage({
          success: () => {
            // 2) 清除已保存文件（如下载的图片等）
            uni.getSavedFileList({
              success: (listRes) => {
                const files = (listRes && listRes.fileList) || []
                if (files.length === 0) {
                  uni.hideLoading()
                  uni.showToast({ title: '缓存已清除', icon: 'success' })
                  return
                }

                let removed = 0
                files.forEach((f) => {
                  uni.removeSavedFile({
                    filePath: f.filePath,
                    success: () => {
                      removed++
                      if (removed === files.length) {
                        uni.hideLoading()
                        uni.showToast({ title: '缓存已清除', icon: 'success' })
                      }
                    },
                    fail: (err) => {
                      console.error('removeSavedFile fail', err)
                      // 仍然计数，避免卡住进度；最后提示部分清除
                      removed++
                      if (removed === files.length) {
                        uni.hideLoading()
                        uni.showToast({ title: '部分缓存已清除', icon: 'none' })
                      }
                    }
                  })
                })
              },
              fail: (err) => {
                const errMsg = (err && err.errMsg) ? err.errMsg : JSON.stringify(err)
                if (/ENOENT|no such file|no such directory/i.test(errMsg)) {
                  console.warn('getSavedFileList: missing file store dir, treating as no files', errMsg)
                  uni.hideLoading()
                  uni.showToast({ title: '缓存已清除', icon: 'success' })
                } else {
                  console.warn('getSavedFileList fail, platform may not support file list', err)
                  uni.hideLoading()
                  // 仍以成功提示结束，但说明不能列出文件
                  uni.showToast({ title: '缓存已清除（无法列出文件）', icon: 'success' })
                }
              }
            })
          },
          fail: (err) => {
            console.error('缓存清理失败', err)
            uni.hideLoading()
            uni.showToast({ title: '缓存清理失败', icon: 'none' })
          }
        })
      }
    }
  })
}
function goUserDetail() {
  const token = uni.getStorageSync('token')
  if (!token) {
    // 未登录，跳转到登录页
    uni.navigateTo({ url: '/pages/login/login' })
    return
  }

  // 已登录，进入个人详情
  uni.navigateTo({
    url: '/subpkg/userDetail/userDetail'
  })
}

</script>

<style scoped>
/* 禁用长按高亮/选择 */
.user-page, .func-item, .profile-card, .icon-wrap, .func-main {
  -webkit-tap-highlight-color: transparent;
  -webkit-touch-callout: none;
  -webkit-user-select: none;
  -moz-user-select: none;
  -ms-user-select: none;
  user-select: none;
}

 .user-page {
  min-height: 100vh;
  background: #f7f8fa;
  padding-bottom: 32px;
}

.icon {
  width: 40rpx;
  height: 40rpx;
}
.profile-card {
  background: #fff;
  border-radius: 20rpx;
  margin: 32rpx 24rpx 0 24rpx;
  padding: 32rpx 24rpx 24rpx 24rpx;
  display: flex;
  flex-direction: row;
  align-items: center;
  box-shadow: 0 2px 12px #eee;
}
.avatar {
  width: 100rpx;
  height: 100rpx;
  border-radius: 50rpx;
  background: #eee;
  margin-right: 24rpx;
}
.profile-info {
  display: flex;
  flex-direction: column;
}
.nickname {
  font-size: 28rpx;
  font-weight: bold;
  color: #333;
}
.uid {
  font-size: 20rpx;
  color: #aaa;
}
.section {
  background: #fff;
  border-radius: 20rpx;
  margin: 24rpx 24rpx 0 24rpx;
  padding: 32rpx 24rpx 32rpx 24rpx;
}
.section-title {
  font-size: 34rpx;
  font-weight: bold;
  color: #222;
  margin-bottom: 24rpx;
}
.func-list {
  display: flex;
  flex-direction: column;
}
.func-item {
  display: flex;
  flex-direction: row;
  align-items: center;
  padding: 36rpx 0;
  border-bottom: none;
  padding-right: 10rpx;
  cursor: pointer;
}
.icon-wrap{
  width: 40rpx;
  height: 40rpx;
  border-radius: 0;
  background: transparent;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-right: 32rpx; 
  transform: translateY(-8rpx);
}
.func-icon {
  width: 22rpx;
  height: 22rpx;
}
.func-main{
  flex: 1;
  display: flex;
  align-items: center;
}
.func-name {
  font-size: 30rpx;
  color: #222;
  line-height: 22rpx; 
}
.chevron{
  color: #c0c9c6;
  font-size: 36rpx;
  transform: translateX(-10rpx); 
}
</style>
