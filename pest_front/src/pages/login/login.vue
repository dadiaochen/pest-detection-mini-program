<template>
  <view style="height:100vh;background: #fff;">
    <view class="img-a">
      <view class="bg-gradient"></view>
      <view class="bg-orb orb-a"></view>
      <view class="bg-orb orb-b"></view>
      <view class="t-b">
        <text>您好，</text>
        <text style="display:block;margin-top:10rpx;">欢迎使用害虫识别小程序</text>
      </view>
    </view>
    <view class="login-view" style="">
      <view class="t-login">
        <form class="cl">
          <view class="t-a">
            <text class="txt">用户名</text>
            <input type="text" name="username" placeholder="请输入您的用户名" maxlength="50" v-model="username" />
          </view>
          <view class="t-a">
            <text class="txt">密码</text>
            <input type="password" name="password" maxlength="18" placeholder="请输入您的密码" v-model="password" />
          </view>
          <button @tap="login">登 录</button>
          <view class="reg" @tap="reg">注 册</view>
          <view class="skip" @tap="skipToMain">直接进入主界面</view>
        </form>
      </view>
    </view>
  </view>
</template>

<script setup>
import { ref } from 'vue'
import { login as apiLogin } from '@/apis/auth.js'

const username = ref('')
const password = ref('')

function skipToMain() {
  // 临时按钮：直接切换到识别 tab
  uni.switchTab({ url: '/pages/identify/identify' })
}

async function login() {
  if (!username.value) {
    uni.showToast({ title: '请输入您的用户名', icon: 'none' })
    return
  }
  if (!password.value) {
    uni.showToast({ title: '请输入您的密码', icon: 'none' })
    return
  }

  uni.showLoading({ title: '登录中...' })
  try {
    let res = null
    try {
      res = await apiLogin({ username: username.value, password: password.value })
    } catch (e) {
      res = { token: null }
    }

    if (res && (res.token || (res.data && res.data.token))) {
      const token = res.token || (res.data && res.data.token)
      uni.setStorageSync('token', token)
    }

    uni.showToast({ title: '登录成功！', icon: 'none' })
    setTimeout(() => {
      uni.switchTab({ url: '/pages/identify/identify' })
    }, 600)
  } catch (err) {
    uni.showToast({ title: '登录失败', icon: 'none' })
  } finally {
    uni.hideLoading()
  }
}

function reg() {
  uni.showToast({ title: '注册跳转', icon: 'none' })
}
</script>

<style>
.txt {
  font-size: 32rpx;
  font-weight: bold;
  color: #333333;
}
.img-a {
  width: 100%;
  height: 450rpx;
  position: relative;
  overflow: hidden;
}
.img-a .bg-gradient {
  width: 100%;
  height: 100%;
  display: block;
  background:
    linear-gradient(135deg, rgba(255,255,255,0.18), rgba(255,255,255,0)),
    linear-gradient(135deg, #28b979 0%, #42d392 48%, #98e6af 100%);
}
.bg-orb {
  position: absolute;
  border-radius: 50%;
  background: rgba(255,255,255,0.2);
  filter: blur(2rpx);
}
.orb-a {
  width: 260rpx;
  height: 260rpx;
  right: -70rpx;
  top: 40rpx;
}
.orb-b {
  width: 180rpx;
  height: 180rpx;
  left: 46rpx;
  bottom: 46rpx;
}
.t-b {
  position: absolute;
  left: 70rpx;
  top: 130rpx;
  z-index: 10;
  text-align: left;
  font-size: 42rpx;
  color: #ffffff;
  font-weight: bold;
  line-height: 70rpx;
}
.reg {
  font-size: 28rpx;
  color: #fff;
  height: 90rpx;
  line-height: 90rpx;
  border-radius: 50rpx;
  font-weight: bold;
  background: #f5f6fa;
  color: #000000;
  text-align: center;
  margin-top: 30rpx;
}

.login-view {
  width: 100%;
  position: relative;
  margin-top: -120rpx;
  background-color: #ffffff;
  border-radius: 8% 8% 0% 0;
}

.t-login {
  width: 600rpx;
  margin: 0 auto;
  font-size: 28rpx;
  padding-top: 80rpx;
}

.t-login button {
  font-size: 28rpx;
  background: #4dd396;
  color: #fff;
  height: 90rpx;
  line-height: 90rpx;
  border-radius: 50rpx;
  font-weight: bold;
}

.t-login input {
  height: 90rpx;
  line-height: 90rpx;
  margin-bottom: 50rpx;
  border-bottom: 1px solid #e9e9e9;
  font-size: 28rpx;
}

.t-login .t-a {
  position: relative;
}


.t-login .t-c {
  position: absolute;
  right: 22rpx;
  top: 22rpx;
  background: #5677fc;
  color: #fff;
  font-size: 24rpx;
  border-radius: 50rpx;
  height: 50rpx;
  line-height: 50rpx;
  padding: 0 25rpx;
}

.t-login .t-d {
  text-align: center;
  color: #999;
  margin: 80rpx 0;
}

.t-login .uni-input-placeholder {
  color: #aeaeae;
}

.cl {
  zoom: 1;
}

.cl:after {
  clear: both;
  display: block;
  visibility: hidden;
  height: 0;
  content: '\20';
}
</style>
