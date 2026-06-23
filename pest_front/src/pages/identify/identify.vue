<template>
  <view class="container">
    <CustomNavbar title="识别" color="#fff" bgColor="#42d392" :flat="true" :style="navbarStyle" />

    <view class="arc-bg"></view>

    <view class="main">
      <block v-if="!selectedImage">
        <view class="camera-circle" @click="takePhoto">
          <view class="camera-icon">
            <uni-icons type="camera" size="120" color="#fff"></uni-icons>
          </view>
        </view>

        <button class="upload-btn" @click="takePhoto">拍照上传</button>
        <text class="album-text" @click="chooseFromAlbum">从相册中选择</text>
      </block>

      <block v-else>
        <view class="preview-box">
          <image :src="selectedImage" mode="aspectFit" class="preview-img"></image>
          <view class="close-btn" @click="clearImage">x</view>
        </view>

        <button class="upload-btn primary-btn" @click="startIdentify" :disabled="isIdentifying">
          {{ isIdentifying ? '正在识别...' : '开始识别' }}
        </button>

        <text class="album-text" @click="clearImage">重新选择图片</text>
      </block>
    </view>
  </view>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import CustomNavbar from '@/components/CustomNavbar.vue'
import { identifyPest, preprocessImage } from '@/apis/identify'

const navbarStyle = ref('')
const selectedImage = ref('')
const isIdentifying = ref(false)
const defaultAlgorithm = 'yolov8'

onMounted(() => {
  const info = uni.getSystemInfoSync()
  const top = info.safeAreaInsets?.top || info.statusBarHeight || 0
  navbarStyle.value = `padding-top: ${top}px; height: ${top + 44}px;`
})

function doPreprocess(tempFilePath) {
  uni.showLoading({ title: 'AI 预处理中...' })

  preprocessImage(tempFilePath).then((resultData) => {
    if (resultData && typeof resultData === 'object' && resultData.tempFilePath) {
      uni.hideLoading()
      selectedImage.value = resultData.tempFilePath
    } else if (resultData && typeof resultData === 'string' && resultData.startsWith('data:image')) {
      const fs = uni.getFileSystemManager()
      const base64Str = resultData.replace(/^data:image\/\w+;base64,/, '')
      const newFilePath = `${wx.env.USER_DATA_PATH}/preprocessed_${Date.now()}.jpg`

      fs.writeFile({
        filePath: newFilePath,
        data: base64Str,
        encoding: 'base64',
        success: () => {
          uni.hideLoading()
          selectedImage.value = newFilePath
        },
        fail: (err) => {
          uni.hideLoading()
          console.error('write preprocessed image failed', err)
          uni.showToast({ title: '转换失败，使用原图', icon: 'none' })
          selectedImage.value = tempFilePath
        }
      })
    } else {
      uni.hideLoading()
      console.warn('preprocess returned unexpected payload', resultData)
      uni.showToast({ title: '预处理失败，使用原图', icon: 'none' })
      selectedImage.value = tempFilePath
    }
  }).catch((err) => {
    uni.hideLoading()
    console.error('preprocess upload failed', err)
    uni.showToast({ title: '网络错误，使用原图', icon: 'none' })
    selectedImage.value = tempFilePath
  })
}

function takePhoto() {
  uni.navigateTo({
    url: '/subpkg/camera/camera',
    events: {
      acceptImage: (path) => {
        console.log('相机页面传回图片:', path)
        doPreprocess(path)
      }
    }
  })
}

function chooseFromAlbum() {
  uni.chooseImage({
    count: 1,
    sourceType: ['album'],
    success: (res) => {
      const tempPath = res.tempFilePaths && res.tempFilePaths[0]
      if (tempPath) {
        doPreprocess(tempPath)
      }
    }
  })
}

function clearImage() {
  selectedImage.value = ''
}

function startIdentify() {
  if (!selectedImage.value) return

  isIdentifying.value = true
  uni.showLoading({ title: '正在分析...' })

  identifyPest(selectedImage.value, defaultAlgorithm).then((data) => {
    uni.hideLoading()
    isIdentifying.value = false

    if (data) {
      data.localImagePath = selectedImage.value
    }

    uni.setStorageSync('identifyResult', data)
    uni.navigateTo({ url: '/subpkg/result/result' })
  }).catch((err) => {
    uni.hideLoading()
    isIdentifying.value = false
    console.error('identify error', err)
    uni.showToast({ title: '识别失败，请重试', icon: 'none' })
  })
}
</script>

<style scoped>
.container {
  min-height: 100vh;
  background: #f8f8f8;
  position: relative;
}

.arc-bg {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 56vh;
  min-height: 520rpx;
  transform: translateY(9vh);
  background: linear-gradient(0deg, #42d392 100%, #2db97a 100%);
  border-bottom-left-radius: 50% 10%;
  border-bottom-right-radius: 50% 10%;
  z-index: 0;
}

.main {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 8vh;
  position: relative;
  z-index: 1;
}

.camera-circle {
  width: 300rpx;
  height: 300rpx;
  border-radius: 50%;
  background: linear-gradient(135deg, #4dd396 0%, #35c486 100%);
  border: 8rpx solid rgba(255, 255, 255, 0.3);
  display: flex;
  align-items: center;
  justify-content: center;
  margin-bottom: 80rpx;
  box-shadow: 0 20rpx 60rpx rgba(0, 0, 0, 0.15);
  cursor: pointer;
  position: relative;
}

.camera-circle:active {
  transform: scale(0.95);
}

.camera-circle::after {
  content: '';
  position: absolute;
  left: 50%;
  top: 50%;
  transform: translate(-50%, -50%);
  width: 380rpx;
  height: 380rpx;
  border-radius: 50%;
  border: 6rpx solid rgba(255, 255, 255, 0.12);
  animation: pulseRing 2.6s ease-out infinite;
}

@keyframes pulseRing {
  0% {
    transform: translate(-50%, -50%) scale(0.9);
    opacity: 0.7;
  }

  100% {
    transform: translate(-50%, -50%) scale(1.2);
    opacity: 0;
  }
}

.preview-box {
  width: 500rpx;
  height: 500rpx;
  background: #fff;
  border-radius: 30rpx;
  margin-bottom: 60rpx;
  position: relative;
  box-shadow: 0 16rpx 40rpx rgba(0, 0, 0, 0.15);
  display: flex;
  align-items: center;
  justify-content: center;
  overflow: hidden;
  border: 8rpx solid rgba(255, 255, 255, 0.6);
}

.preview-img {
  width: 100%;
  height: 100%;
}

.close-btn {
  position: absolute;
  top: 20rpx;
  right: 20rpx;
  width: 50rpx;
  height: 50rpx;
  background: rgba(0, 0, 0, 0.5);
  color: #fff;
  border-radius: 50%;
  text-align: center;
  line-height: 48rpx;
  font-size: 32rpx;
  z-index: 2;
  cursor: pointer;
}

.upload-btn {
  width: 500rpx;
  height: 88rpx;
  background: #fff;
  color: #42d392;
  border-radius: 44rpx;
  font-size: 32rpx;
  font-weight: bold;
  margin-bottom: 40rpx;
  box-shadow: 0 8rpx 24rpx rgba(0, 0, 0, 0.1);
  display: flex;
  align-items: center;
  justify-content: center;
}

.upload-btn.primary-btn {
  background: #fff;
  color: #42d392;
  border: 4rpx solid #fff;
}

.upload-btn:active {
  transform: scale(0.98);
}

.album-text {
  font-size: 28rpx;
  color: rgba(255, 255, 255, 0.9);
  margin-bottom: 100rpx;
  text-decoration: underline;
}
</style>
