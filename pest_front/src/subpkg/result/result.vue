<template>
  <view class="page-root">
    <CustomNavbar title="识别结果" color="#222" bgColor="#fff" :showLeftIcon="true" />
    
    <scroll-view scroll-y class="content-scroll" :show-scrollbar="false">
      <view class="detail-page">
        
        <view class="hero-container">
          <image 
            class="hero-img" 
            :src="heroImage || defaultImage" 
            mode="widthFix" 
            @load="onImageLoad"
            @tap="drawAndPreview" 
          />
          
          <view class="boxes-layer" v-if="imgInfo.width > 0">
            <view 
              class="bounding-box" 
              v-for="(box, i) in allBoxes" 
              :key="i"
              :style="getBoxStyle(box)"
            >
              <text class="box-label" :class="{ 'label-bottom': box.bbox[1] < 50 }">
                {{ box.category }} {{ Math.round(box.confidence * 100) }}%
              </text>
            </view>
          </view>
        </view>

        <view class="content">
          <view class="stat-card">
            <view class="stat-header">
              <text class="col-name">害虫名称</text>
              <text class="col-conf">置信度</text>
              <text class="col-count">数量</text>
              <text class="col-action">详情</text>
            </view>
            
            <view class="stat-list" v-if="pests.length > 0">
              <view 
                class="stat-item" 
                v-for="(p, i) in pests" 
                :key="i" 
                @tap="openDetail(i)"
                :class="{ active: activeIndex === i }"
              >
                <view class="col-name">
                  <image class="mini-thumb" :src="p.dbImage || heroImage || defaultImage" mode="aspectFill" />
                  <view class="name-wrapper">
                    <text class="name-text">{{ p.name }}</text>
                  </view>
                </view>
                <view class="col-conf">{{ p.confidence ? Math.round(p.confidence * 100) + '%' : '-' }}</view>
                <view class="col-count">{{ p.count }}</view>
                <view class="col-action">
                  <view class="info-icon">i</view>
                </view>
              </view>
            </view>
            
            <view class="empty-state" v-else>
              <text>未检测到害虫</text>
            </view>
          </view>

          <view class="bottom-space" />
        </view>
      </view>
    </scroll-view>

    <view class="modal-mask" v-if="showModal" :class="{ closing: isClosing }" @tap="closeDetail">
      <view class="modal-panel" @tap.stop>
        <view class="modal-header">
          <text class="modal-title">{{ selected.name }}</text>
          <view class="close-btn" @tap="closeDetail">×</view>
        </view>
        
        <scroll-view scroll-y class="modal-body" :show-scrollbar="false">
          <image class="modal-hero-img" :src="selected.dbImage || defaultImage" mode="aspectFit" @tap="openDetailPreview" />
          
          <view class="modal-meta">
            <view class="en-name" v-if="selected.scientificName">{{ selected.scientificName }}</view>
            <view class="chips">
              <text class="chip" v-if="selected.order">{{ selected.order }}</text>
              <text class="chip" v-if="selected.family">{{ selected.family }}</text>
              <text class="chip" v-if="selected.genus">{{ selected.genus }}</text>
              <text class="chip" v-if="selected.species">{{ selected.species }}</text>
            </view>
          </view>

          <view class="section-block" v-if="selected.morphology">
            <view class="block-title">形态特征</view>
            <view class="block-content">{{ selected.morphology }}</view>
          </view>

          <view class="section-block" v-if="selected.harms && selected.harms.length">
            <view class="block-title">危害</view>
            <view class="bullets">
              <view class="bullet" v-for="(harm, i) in selected.harms" :key="i">{{ harm }}</view>
            </view>
          </view>

          <view class="section-block" v-if="selected.measures && selected.measures.length">
            <view class="block-title">防治措施</view>
            <view class="bullets">
              <view class="bullet" v-for="(m, i) in selected.measures" :key="i">{{ m }}</view>
            </view>
          </view>
          
          <view class="safe-bottom"></view>
        </scroll-view>
      </view>
    </view>

    <canvas 
      canvas-id="bboxCanvas" 
      :style="{ width: imgInfo.width + 'px', height: imgInfo.height + 'px', position: 'absolute', left: '-9999px', top: '-9999px' }"
    ></canvas>

  </view>
</template>

<script setup>
import { ref, computed, getCurrentInstance } from 'vue'
import { onLoad } from '@dcloudio/uni-app'
import CustomNavbar from '@/components/CustomNavbar.vue'
import { searchPestIds, getPestDetail } from '@/apis/knowledge.js'
import { resolveDisplayImage } from '@/apis/cloud'

const defaultImage = '/static/default-pest.png'
const pests = ref([])
const allBoxes = ref([]) 
const heroImage = ref('')
const activeIndex = ref(0)
const showModal = ref(false)
const isClosing = ref(false)
const imgInfo = ref({ width: 0, height: 0, displayWidth: 0 })

const selected = computed(() => pests.value[activeIndex.value] || {})

// 害虫字典
const PEST_DICT = {
  "diamondback moth": "小菜蛾",
  "bemisia tabaci gennadius": "烟粉虱",
  "Phyllotreta striolata": "黄曲条跳甲",
  "Thripidae": "蓟马",
  "Syrphidae": "食蚜蝇",
  "corn_borer": "玉米螟",
  "aphis gossypii": "棉蚜"
}

const PEST_IMAGE_DICT = {
  "diamondback moth": "/static/default-pest.png",
  "bemisia tabaci gennadius": "/static/default-pest.png",
  "Phyllotreta striolata": "/static/default-pest.png",
  "Thripidae": "/static/default-pest.png",
  "Syrphidae": "/static/default-pest.png"
}

onLoad(async () => {
  try {
    const resultData = uni.getStorageSync('identifyResult');
    if (resultData && resultData.data) {
      if (resultData.localImagePath) {
        heroImage.value = resultData.localImagePath;
      }

      if (resultData.data.rawResult) {
        const rawList = JSON.parse(resultData.data.rawResult);
        allBoxes.value = rawList; 
        
        const groups = {};
        rawList.forEach(item => {
          const name = item.category;
          if (!groups[name]) groups[name] = { items: [], maxConfidence: 0 };
          groups[name].items.push(item);
          if (item.confidence > groups[name].maxConfidence) groups[name].maxConfidence = item.confidence;
        });

        const mergedPests = [];
        for (const categoryName in groups) {
          const group = groups[categoryName];
          const cnName = PEST_DICT[categoryName] || categoryName;
          mergedPests.push({
            name: cnName,
            scientificName: categoryName,
            confidence: group.maxConfidence,
            count: group.items.length,
            order: "", family: "", genus: "", species: "",
            morphology: "正在加载详情...",
            harms: [],
            measures: [],
            dbImage: PEST_IMAGE_DICT[categoryName] || defaultImage
          });
        }
        pests.value = mergedPests;

        if (pests.value.length > 0) {
            await Promise.all(pests.value.map(pestItem => fetchPestDetails(pestItem)));
        }
      }
    }
  } catch (e) {
    console.error("数据解析失败:", e);
  }
})

function onImageLoad(e) {
  imgInfo.value = {
    width: e.detail.width,
    height: e.detail.height,
    displayWidth: uni.getSystemInfoSync().windowWidth
  };
}

function getBoxStyle(box) {
  if (imgInfo.value.width === 0) return {};
  const scale = imgInfo.value.displayWidth / imgInfo.value.width;
  const [x1, y1, x2, y2] = box.bbox;
  return {
    left: (x1 * scale) + 'px',
    top: (y1 * scale) + 'px',
    width: ((x2 - x1) * scale) + 'px',
    height: ((y2 - y1) * scale) + 'px'
  };
}

// ==========================================
// 【核心升级】智能画框算法
// ==========================================
function drawAndPreview() {
  if (!heroImage.value || imgInfo.value.width === 0) return;
  
  uni.showLoading({ title: '生成大图...' });
  const instance = getCurrentInstance();
  const ctx = uni.createCanvasContext('bboxCanvas', instance);
  
  const imgW = imgInfo.value.width;
  const imgH = imgInfo.value.height;

  // 1. 画原图
  ctx.drawImage(heroImage.value, 0, 0, imgW, imgH);
  
  // 2. 动态计算基础参数
  // 字体大小占图片宽度的 3% (太小看不清，太大挡图)
  const baseFontSize = Math.max(16, Math.floor(imgW * 0.03)); 
  const lineHeight = baseFontSize * 1.3;
  const padding = baseFontSize * 0.4;
  const strokeW = Math.max(3, Math.floor(imgW * 0.005));

  allBoxes.value.forEach(box => {
    const [x1, y1, x2, y2] = box.bbox;
    const w = x2 - x1;
    const h = y2 - y1;
    
    // --- 步骤 A：画红框 ---
    ctx.setStrokeStyle('#FF0000');
    ctx.setLineWidth(strokeW);
    ctx.strokeRect(x1, y1, w, h);
    
    // --- 步骤 B：准备文字内容 ---
    const text = `${box.category} ${Math.round(box.confidence * 100)}%`;
    ctx.setFontSize(baseFontSize);
    
    // 计算文字换行
    // 最大允许宽度：不能超过图片宽度的一半，也不能小于框的宽度
    const maxTextWidth = Math.min(imgW * 0.5, Math.max(w * 1.5, 200)); 
    const lines = getLines(ctx, text, maxTextWidth);
    
    // 计算背景框总高度和宽度
    let maxLineWidth = 0;
    // 由于 measureText 在小程序 canvas 中可能不准确，这里用字符估算兜底
    // lines.forEach(line => { const m = ctx.measureText(line); if(m.width > maxLineWidth) maxLineWidth = m.width; });
    // 如果 measureText 不可用，可以用 lines 长度估算，这里假设它可用
    maxLineWidth = maxTextWidth; // 简化：直接用限制宽度作为背景宽，或者根据字数估算

    const bgW = maxLineWidth + (padding * 2);
    const bgH = (lines.length * lineHeight) + (padding * 2);

    // --- 步骤 C：智能定位 (上下左右判断) ---
    
    // 1. 垂直方向：优先在上方，如果上方空间不够 (y1 < bgH)，就放下方
    let drawY = y1 - bgH; 
    let isBottom = false;
    if (y1 < bgH) {
        drawY = y1; // 改为从红框顶部开始往下画（画在框内/下）
        // 如果框太小放不下，就画在框下面
        if (h < bgH) {
             drawY = y2;
        }
        isBottom = true;
    }

    // 2. 水平方向：优先左对齐，如果右边溢出 (x1 + bgW > imgW)，改为右对齐
    let drawX = x1;
    if (x1 + bgW > imgW) {
        drawX = imgW - bgW; // 靠右边界
    }
    // 防止左边溢出
    if (drawX < 0) drawX = 0;

    // --- 步骤 D：绘制背景和文字 ---
    
    // 画红色背景
    ctx.setFillStyle('rgba(255, 0, 0, 0.7)'); // 70% 透明度，防止完全遮挡
    ctx.fillRect(drawX, drawY, bgW, bgH);
    
    // 画文字
    ctx.setFillStyle('#FFFFFF');
    ctx.setTextBaseline('top'); // 文字基线设为顶部
    
    lines.forEach((line, index) => {
        ctx.fillText(line, drawX + padding, drawY + padding + (index * lineHeight));
    });
  });
  
  // 3. 导出预览
  ctx.draw(false, () => {
    setTimeout(() => {
      uni.canvasToTempFilePath({
        canvasId: 'bboxCanvas',
        width: imgW,
        height: imgH,
        destWidth: imgW,
        destHeight: imgH,
        success: (res) => {
          uni.hideLoading();
          uni.previewImage({
            urls: [res.tempFilePath],
            current: 0
          });
        },
        fail: (err) => {
          uni.hideLoading();
          uni.previewImage({ urls: [heroImage.value] });
        }
      });
    }, 400); 
  });
}

// 辅助函数：文字自动换行计算
function getLines(ctx, text, maxWidth) {
    const characters = text.split('');
    const lines = [];
    let currentLine = characters[0];

    for (let i = 1; i < characters.length; i++) {
        const char = characters[i];
        const width = ctx.measureText(currentLine + char).width;
        if (width < maxWidth) {
            currentLine += char;
        } else {
            lines.push(currentLine);
            currentLine = char;
        }
    }
    lines.push(currentLine);
    return lines;
}

function openDetailPreview() {
  const url = selected.value.dbImage || defaultImage;
  uni.previewImage({ urls: [url], current: 0 });
}

async function fetchPestDetails(pestItem) {
  try {
    const searchRes = await searchPestIds(pestItem.name);
    const ids = searchRes.data || searchRes;
    if (ids && ids.length > 0) {
      const detailRes = await getPestDetail(ids[0]);
      const info = detailRes.data || detailRes;
      if (info) {
        pestItem.morphology = info.morphology || "暂无形态描述";
        pestItem.order = info.order || "";
        pestItem.family = info.family || "";
        pestItem.genus = info.genus || "";
        pestItem.species = info.species || "";
        pestItem.harms = formatList(info.damageSymptoms || info.harms);
        pestItem.measures = formatList(info.controlMethods || info.measures);
        if (info.image) {
           pestItem.dbImage = await resolveDisplayImage(info.image, pestItem.dbImage || defaultImage);
        }
      }
    } else {
      pestItem.morphology = "知识库中暂未收录此害虫";
    }
  } catch (e) {
    console.error(`查询 ${pestItem.name} 失败:`, e);
    pestItem.morphology = "知识库中暂未收录此害虫";
    pestItem.dbImage = pestItem.dbImage || defaultImage;
  }
}

function formatList(content) {
  if (!content) return [];
  if (Array.isArray(content)) return content;
  return content.split(/[\n。]/).filter(item => item.trim().length > 0);
}

function openDetail(i) {
  if (i >= 0 && i < pests.value.length) {
    activeIndex.value = i
    showModal.value = true
    isClosing.value = false
  }
}

function closeDetail() {
  isClosing.value = true
  setTimeout(() => {
    showModal.value = false
    isClosing.value = false
  }, 400)
}
</script>

<style scoped>
.page-root {
  height: 100vh;
  display: flex; flex-direction: column; overflow: hidden;
  background: linear-gradient(180deg, #eef2f3 0%, #f7f9fa 100%);
}
.content-scroll { flex: 1; height: 0; overflow: hidden; }
.detail-page { background-color: transparent; min-height: auto; overflow: visible; }

.hero-container { position: relative; width: 100%; }
.hero-img { width: 100%; display: block; }

/* 页面 CSS 红框样式 */
.boxes-layer {
  position: absolute; top: 0; left: 0; right: 0; bottom: 0; pointer-events: none; 
}
.bounding-box {
  position: absolute; border: 4rpx solid #ff0000; background-color: rgba(255, 0, 0, 0.1); box-sizing: border-box;
}
.box-label {
  position: absolute; 
  top: -34rpx; /* 默认在上面 */
  left: -4rpx; 
  background: #ff0000; color: #fff; font-size: 20rpx; padding: 2rpx 8rpx; border-radius: 4rpx 4rpx 0 0; 
  white-space: nowrap;
  max-width: 300rpx; /* CSS层也限制一下宽度 */
  overflow: hidden;
  text-overflow: ellipsis;
}
/* 智能标签：如果加了这个类，文字显示在框下面 */
.box-label.label-bottom {
  top: 100% !important; /* 移到框下面 */
  border-radius: 0 0 4rpx 4rpx;
}

.content { position: relative; z-index: 2; padding: 32rpx 24rpx; }
.stat-card {
  background: #fff; border-radius: 32rpx; padding: 0;
  box-shadow: 0 12rpx 32rpx rgba(0,0,0,0.04), 0 4rpx 12rpx rgba(0,0,0,0.02); overflow: hidden;
}
.stat-header {
  display: flex; align-items: center; padding: 24rpx 32rpx;
  background: #fafafa; border-bottom: 1rpx solid #eee;
  font-size: 26rpx; color: #999; font-weight: 600;
}

/* 列表布局优化 */
.stat-list { margin-top: 0; }
.stat-item {
  display: flex; 
  align-items: center; 
  padding: 24rpx 32rpx;
  border-bottom: 1rpx solid #f5f5f5; 
  transition: all 0.2s;
}
.stat-item:active { background: #f9f9f9; }
.stat-item.active { background: #f0fdf4; }

.col-name { 
  flex: 1; 
  display: flex; 
  align-items: center; 
  gap: 20rpx; 
  margin-right: 20rpx; 
  min-width: 0; 
}
.mini-thumb {
  width: 88rpx; height: 88rpx; border-radius: 16rpx;
  background: #eee; flex-shrink: 0; 
  box-shadow: 0 4rpx 12rpx rgba(0,0,0,0.08);
}
.name-wrapper {
  flex: 1; 
  display: flex;
  flex-direction: column;
  min-width: 0; /* 关键：允许子元素收缩 */
}
.name-text { 
  font-size: 32rpx; 
  color: #333; 
  font-weight: 600; 
  letter-spacing: 1rpx;
  white-space: normal; 
  word-break: break-all;
  line-height: 1.4;
}

.col-conf { width: 110rpx; text-align: center; flex-shrink: 0; font-size: 30rpx; color: #10b981; font-weight: 600; }
.col-count { width: 80rpx; text-align: center; flex-shrink: 0; font-size: 30rpx; color: #333; font-weight: 700; }
.col-action { width: 60rpx; display: flex; justify-content: flex-end; flex-shrink: 0; }
.info-icon {
  width: 48rpx; height: 48rpx; border-radius: 50%;
  background: #f0fdf4; color: #10b981; display: flex; align-items: center;
  justify-content: center; font-size: 30rpx; font-weight: 700; font-family: serif; border: 2rpx solid #d1fae5;
}

.stat-header .col-name { flex: 1; }
.stat-header .col-conf { width: 110rpx; text-align: center; }
.stat-header .col-count { width: 80rpx; text-align: center; }
.stat-header .col-action { width: 60rpx; }

/* 弹窗样式 */
.modal-mask {
  position: fixed; top: 0; left: 0; right: 0; bottom: 0;
  background: rgba(0,0,0,0.5); backdrop-filter: blur(4px); z-index: 999;
  display: flex; align-items: flex-end; animation: fadeIn 0.2s ease-out forwards;
}
.modal-mask.closing { animation: fadeOut 0.2s ease-in forwards; animation-delay: 0.2s; }
.modal-panel {
  width: 100%; height: 85vh; background: #fff; border-radius: 40rpx 40rpx 0 0;
  display: flex; flex-direction: column; overflow: hidden;
  box-shadow: 0 -10rpx 40rpx rgba(0,0,0,0.1); transform: translateY(100%);
  animation: slideUp 0.5s cubic-bezier(0.19, 1, 0.22, 1) forwards; animation-delay: 0.15s;
}
.modal-mask.closing .modal-panel { animation: slideDown 0.25s ease-in forwards; animation-delay: 0s; }
@keyframes slideUp { from { transform: translateY(100%); } to { transform: translateY(0); } }
@keyframes slideDown { from { transform: translateY(0); } to { transform: translateY(100%); } }
@keyframes fadeIn { from { opacity: 0; } to { opacity: 1; } }
@keyframes fadeOut { from { opacity: 1; } to { opacity: 0; } }
.modal-header {
  padding: 32rpx 40rpx; display: flex; align-items: center; justify-content: space-between;
  border-bottom: 1rpx solid #f0f0f0; background: #fff;
}
.modal-title { font-size: 38rpx; font-weight: 700; color: #222; }
.close-btn { font-size: 52rpx; color: #ccc; line-height: 1; padding: 10rpx; margin-right: -10rpx; }
.modal-body { flex: 1; padding: 0 40rpx 40rpx 40rpx; box-sizing: border-box; overflow-y: auto; }
.modal-hero-img {
  width: 100%; height: 400rpx; border-radius: 24rpx; margin-top: 40rpx;
  box-shadow: 0 8rpx 24rpx rgba(0,0,0,0.1);
}
.modal-meta { margin-top: 32rpx; }
.en-name { font-size: 30rpx; color: #888; font-style: italic; font-family: serif; }
.chips { margin-top: 20rpx; display: flex; flex-wrap: wrap; gap: 16rpx; }
.chip { padding: 10rpx 20rpx; background: #f0fdf4; color: #166534; border-radius: 12rpx; font-size: 24rpx; font-weight: 500; }
.section-block { margin-top: 48rpx; }
.block-title {
  font-size: 34rpx; font-weight: 700; color: #222; margin-bottom: 20rpx;
  display: flex; align-items: center; position: relative; padding-left: 24rpx;
}
.block-title::before {
  content: ''; position: absolute; left: 0; top: 50%; transform: translateY(-50%);
  width: 8rpx; height: 32rpx; background: #10b981; border-radius: 4rpx;
}
.block-content { font-size: 30rpx; color: #444; line-height: 1.8; text-align: justify; }
.bullets { margin-top: 16rpx; }
.bullet {
  position: relative; padding-left: 32rpx; color: #444; line-height: 1.8; font-size: 30rpx; margin-bottom: 12rpx;
}
.bullet::before {
  content: ''; position: absolute; left: 10rpx; top: 20rpx; width: 10rpx; height: 10rpx;
  border-radius: 50%; background: #10b981;
}
.safe-bottom { height: 60rpx; }
.bottom-space { height: 40rpx; }
.empty-state { padding-top: 200rpx; text-align: center; color: #999; }
</style>
