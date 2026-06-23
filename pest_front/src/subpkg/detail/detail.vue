<template>
  <CustomNavbar title="详情" color="#222" bgColor="#fff" showLeftIcon="true" />
  <view class="detail-page">
    <!-- 顶部头图 -->
  <view class="hero" @tap="openPreview(0)">
      <image class="hero-img" :src="pest.image || defaultImage" mode="aspectFill" />
  <view class="hero-overlay"></view>
    </view>

    <!-- 主体内容 -->
    <view class="content">
      <!-- 信息卡片 -->
      <view class="info-card">
  <image class="thumb" :src="pest.image || defaultImage" mode="aspectFill" @tap="openPreview(0)" />
        
        <view class="meta">
          <view class="cn-name">{{ pest.name }}</view>
          <view class="en-name" v-if="pest.scientificName">{{ pest.scientificName }}</view>
          <view class="chips">
            <text class="chip" v-if="pest.order">{{ pest.order }}</text>
            <text class="chip" v-if="pest.family">{{ pest.family }}</text>
            <text class="chip" v-if="pest.genus">{{ pest.genus }}</text>
            <text class="chip" v-if="pest.species">{{ pest.species }}</text>
          </view>
        </view>
      </view>

      <!-- 形态特征 -->
      <view class="section-card" v-if="pest.morphology">
        <view class="section-title">📌 形态特征</view>
        <view class="section-body">{{ pest.morphology }}</view>
      </view>

      <!-- 危害 -->
      <view class="section-card" v-if="pest.harms && pest.harms.length">
        <view class="section-title">⚠️ 危害</view>
        <view class="bullets">
          <view class="bullet" v-for="(harm, i) in pest.harms" :key="i">{{ harm }}</view>
        </view>
      </view>

      <!-- 防治措施 -->
      <view class="section-card" v-if="pest.measures && pest.measures.length">
        <view class="section-title">🛡️ 防治措施</view>
        <view class="bullets">
          <view class="bullet" v-for="(m, i) in pest.measures" :key="i">{{ m }}</view>
        </view>
      </view>

  <view class="bottom-space" />
    </view>

    <!-- 底部操作栏 -->
    <view class="action-bar" safe-area-inset-bottom>
      <view class="action" @tap="goBack">返回</view>
      <view class="action primary" @tap="forwardPest">转发</view>
    </view>
  </view>
  
</template>

<script setup>
import { ref } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import CustomNavbar from '@/components/CustomNavbar.vue'
import { resolveDisplayImage } from '@/apis/cloud'

const defaultImage = '/static/default-pest.png'

// 默认示例，支持被路由参数覆盖
const pest = ref({
  name: '稻纵卷叶螟',
  scientificName: 'Cnaphalocrocis medinalis',
  order: '鳞翅目',
  family: '螟蛾科',
  genus: '卷叶螟属',
  species: '稻纵卷叶螟',
  image: defaultImage,
  morphology:
    '成虫体长8-9毫米，翅展18-20mm，前翅黄褐色，具3条暗褐色横线。幼虫体长约12-15毫米，绿色，头部褐色，常将水稻叶片卷成虫苞取食，造成叶片纵卷，影响光合作用。蛹长约8毫米，红褐色，背部具钩刺。',
  harms: [
    '幼虫卷叶啃食叶肉，导致叶片枯白，严重时全田呈火烧状。',
    '降低光合作用效率，影响穗期养分积累，空秕粒增加。',
    '高发年份可造成明显减产，威胁粮食安全。'
  ],
  measures: [
    '幼虫期喷洒20%氯虫苯甲酰胺悬浮剂3000倍液，重点喷施叶片背面。',
    '成虫期使用频振式杀虫灯或性诱剂诱杀，降低产卵量。',
    '视发生期释放赤眼蜂进行生物防治。'
  ]
})

onLoad(async (options) => {
  // 兼容从路由传参：?data={...} 或 ?pest={...}（需先 encodeURIComponent）
  try {
    const raw = options?.data || options?.pest
    if (raw) {
      const parsed = JSON.parse(decodeURIComponent(raw))
      if (parsed.image) {
        parsed.image = await resolveDisplayImage(parsed.image, defaultImage)
      }
      if (Array.isArray(parsed.images) && parsed.images.length) {
        parsed.images = await Promise.all(
          parsed.images.map((item) => resolveDisplayImage(item, defaultImage))
        )
      }
      pest.value = { ...pest.value, ...parsed }
    }
  } catch (e) {
    // 忽略解析错误，使用默认数据
  }
})

function goBack() {
  uni.navigateBack()
}

function previewImage() {
  // 保持兼容：打开当前 pest 的首张图片
  openPreview(0)
}

/**
 * 转发害虫信息：优先使用平台分享能力，若不可用则复制分享文本到剪贴板并提示
 */
async function forwardPest() {
  const title = pest.value.name || '害虫信息'
  const desc = pest.value.morphology || ''
  const imageUrl = pest.value.image || defaultImage
  const sharePath = `/subpkg/detail/detail?pest=${encodeURIComponent(JSON.stringify(pest.value))}`

  try {
    if (uni.share) {
      // 统一调用（若平台实现）
      uni.share({
        provider: 'weixin',
        scene: 'WXSceneSession',
        type: 0,
        href: sharePath,
        title,
        summary: desc,
        imageUrl
      })
      return
    }

    // 小程序/APP 平台常见的分享接口
    if (uni.shareAppMessage) {
      uni.shareAppMessage({
        title,
        imageUrl,
        path: sharePath
      })
      return
    }
  } catch (e) {
    // 忽略，回退到剪贴板
  }

  // 回退：复制为文本到剪贴板（提供可读文本 + 深度打开的编码路径作为备用）
  try {
    // 更友好的路径（仅包含名称，便于在普通聊天工具中展示）
    const simplePath = `/subpkg/detail/detail?name=${encodeURIComponent(pest.value.name || '')}`
    const shortDesc = desc ? desc.slice(0, 200) + (desc.length > 200 ? '...' : '') : ''
    const text = `${title}\n${shortDesc}\n查看详情（可读）：${simplePath}\n（若在应用内粘贴可直接打开）深度链接：${sharePath}`
    await uni.setClipboardData({ data: text })
    uni.showToast({ title: '分享文本已复制到剪贴板，粘贴发送即可', icon: 'none' })
  } catch (e) {
    uni.showToast({ title: '无法触发分享，请手动复制信息', icon: 'none' })
  }
}

/**
 * 打开图片预览
 * @param {number} startIndex 起始索引（如果 pest.images 存在，则从数组中选择），否则使用 pest.image
 */
function openPreview(startIndex = 0) {
  const imgs = Array.isArray(pest.value.images) && pest.value.images.length
    ? pest.value.images
    : [pest.value.image || defaultImage]

  // 确保 startIndex 在范围内
  const index = Math.max(0, Math.min(startIndex, imgs.length - 1))
  const current = imgs[index] || defaultImage
  // 直接使用 uni.previewImage 打开预览（若图片无法加载，平台会处理失败展示）
  uni.previewImage({ urls: imgs, current, indicator: 'number' })
}
</script>

<style scoped>
.detail-page {
  background-color: #f7f7f7;
  min-height: 100vh;
}

/* 顶部头图 */
.hero {
  position: relative;
  height: 420rpx;
  overflow: hidden;
}
.hero-img {
  width: 100%;
  height: 100%;
}
.hero-overlay {
  position: absolute;
  left: 0;
  right: 0;
  top: 0;
  bottom: 0;
  background: linear-gradient(rgba(0,0,0,0.15), rgba(0,0,0,0.45));
}


/* 主体内容 */
.content {
  position: relative;
  z-index: 2; /* 确保在头图之上 */
  padding: 16rpx 24rpx 24rpx 24rpx;
  margin-top: 0; /* 取消上移，避免被头图遮挡 */
}

.info-card {
  display: flex;
  background: #fff;
  border-radius: 20rpx;
  padding: 24rpx;
  box-shadow: 0 10rpx 30rpx rgba(0,0,0,0.06);
}
.thumb {
  width: 140rpx;
  height: 140rpx;
  border-radius: 16rpx;
  flex-shrink: 0;
}
.meta { flex: 1; margin-left: 20rpx; }
.cn-name { font-size: 36rpx; font-weight: 700; color: #222; }
.en-name { font-size: 26rpx; color: #7b7b7b; margin-top: 6rpx; }
.chips { margin-top: 14rpx; display: flex; flex-wrap: wrap; gap: 10rpx; }
.chip {
  padding: 6rpx 14rpx;
  background: #f1f5f9;
  color: #476079;
  border-radius: 999rpx;
  font-size: 22rpx;
}

.section-card {
  margin-top: 24rpx;
  background: #fff;
  border-radius: 20rpx;
  padding: 22rpx 24rpx;
  box-shadow: 0 10rpx 30rpx rgba(0,0,0,0.05);
}
.section-title {
  font-weight: 700;
  color: #222;
  font-size: 30rpx;
}
.section-body {
  margin-top: 12rpx;
  color: #444;
  line-height: 1.8;
  font-size: 28rpx;
}
.bullets { margin-top: 12rpx; }
.bullet {
  position: relative;
  padding-left: 28rpx;
  color: #444;
  line-height: 1.9;
  font-size: 28rpx;
}
.bullet::before {
  content: '•';
  position: absolute;
  left: 8rpx;
  top: 0;
  color: #50aa3a;
}

.bottom-space { height: 120rpx; }

/* 底部操作栏 */
.action-bar {
  position: sticky;
  z-index: 3;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  gap: 16rpx;
  padding: 16rpx 24rpx 24rpx 24rpx;
  background: rgba(255,255,255,0.9);
  backdrop-filter: saturate(120%) blur(8px);
  box-shadow: 0 -6rpx 20rpx rgba(0,0,0,0.06);
}
.action {
  flex: 1;
  height: 92rpx;
  border-radius: 999rpx;
  background: #f1f5f9;
  color: #333;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 30rpx;
}
.action.primary {
  background: #10b981;
  color: #fff;
}
</style>
