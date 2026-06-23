<template>
	<view class="page">
		<camera
			v-if="!isPreviewing && !isCroppedPreview"
			id="camera"
			device-position="back"
			class="camera"
			@error="onCameraError"
		></camera>
		<image
			v-if="isPreviewing && !isCroppedPreview"
			class="camera frozen-camera"
			:src="capturedImage"
			mode="aspectFill"
		></image>

		<!-- 遮罩与可调取景框（overlay 监听触摸，用于捏合/拖动） -->
		<view
			v-if="!isCroppedPreview"
			class="overlay"
			@touchstart.stop.prevent="onTouchStart"
			@touchmove.stop.prevent="onTouchMove"
			@touchend.stop.prevent="onTouchEnd"
		>
			<view class="mask top" :style="maskTopStyle"></view>
			<view class="mask left" :style="maskLeftStyle"></view>

			<view class="frame" :style="frameStyle"></view>

			<view class="mask right" :style="maskRightStyle"></view>
			<view class="mask bottom" :style="maskBottomStyle"></view>
		</view>

		<!-- 隐藏画布用于裁剪 -->
		<canvas canvas-id="cropCanvas" :style="canvasStyle" :width="canvasW" :height="canvasH"></canvas>

		<!-- 拍照预览（确认或重拍） -->
		<view class="preview-overlay" v-if="isPreviewing">
			<view class="preview-controls">
				<button class="btn cancel" @click="retake">重拍</button>
				<button class="btn shutter" @click="confirmCapture">确认</button>
			</view>
		</view>

		<!-- 裁剪后预览（确认发送识别或返回重拍） -->
		<view class="preview-overlay" v-if="isCroppedPreview">
			<image class="preview-image" :src="croppedImage" mode="aspectFit"></image>
			<view class="preview-controls">
				<button class="btn cancel" @click="retakeFromCropped">重拍</button>
				<button class="btn shutter" @click="sendForIdentify">识别</button>
			</view>
		</view>

		<!-- 底部控制：取消、拍照、缩放控件 -->
		<view class="controls" v-if="!isPreviewing && !isCroppedPreview">
			<button class="btn cancel" @click="close">取消</button>

			<view class="size-controls">
				<button class="small" @click="changeFrameSize(-20)">-</button>
				<text class="size-text">{{ frameSize }}rpx</text>
				<button class="small" @click="changeFrameSize(20)">+</button>
			</view>

			<button class="btn shutter" @click="capture">拍照</button>
		</view>

		<!-- 滑块（可选，兼容触屏精确调整） -->
		<view class="slider-wrap" v-if="!isPreviewing && !isCroppedPreview">
			<slider :min="minSize" :max="maxSize" :value="frameSize" @change="onSliderChange"></slider>
		</view>
	</view>
</template>

<script setup>
import { ref, onMounted, computed, nextTick } from 'vue'
import { identifyPest } from '@/apis/identify'

const cameraCtx = ref(null)
let systemInfo = null
let pxPerRpx = 1 // px per rpx
let screenWidthPx = 0
let screenHeightPx = 0
const cameraRect = ref({ left: 0, top: 0, width: 0, height: 0 }) // px

onMounted(async () => {
	cameraCtx.value = uni.createCameraContext()
	systemInfo = uni.getSystemInfoSync()
	screenWidthPx = systemInfo.windowWidth
	screenHeightPx = systemInfo.windowHeight
	pxPerRpx = screenWidthPx / 750
	// 读取 #camera 的真实位置与尺寸
	await nextTick()
	try {
		uni.createSelectorQuery().select('#camera').boundingClientRect((rect) => {
			if (rect) {
				cameraRect.value = { left: rect.left, top: rect.top, width: rect.width, height: rect.height }
				// 把取景框初始放在 camera 区域居中（单位 rpx）
				const camW_rpx = Math.round(cameraRect.value.width / pxPerRpx)
				const camH_rpx = Math.round(cameraRect.value.height / pxPerRpx)
				frameLeft.value = Math.round((camW_rpx - frameSize.value) / 2) + Math.round(cameraRect.value.left / pxPerRpx)
				frameTop.value = Math.round((camH_rpx - frameSize.value) / 2) + Math.round(cameraRect.value.top / pxPerRpx)

				// 根据 camera 大小自适应 min/max
				const shortSide = Math.min(camW_rpx, camH_rpx)
				minSize.value = Math.max(200, Math.round(shortSide * 0.2))
				maxSize.value = Math.max(minSize.value + 100, Math.round(shortSide * 0.95))
				// 保证当前 frameSize 在新范围内
				if (frameSize.value > maxSize.value) frameSize.value = maxSize.value
				if (frameSize.value < minSize.value) frameSize.value = minSize.value
			}
		}).exec()
	} catch (e) {
		console.warn('selectorQuery camera rect fail', e)
		// fallback: 全屏居中
		frameLeft.value = Math.round((screenWidthRpx() - frameSize.value) / 2)
		// fallback 根据屏幕尺寸设置 min/max
		const screenShort = Math.min(screenWidthRpx(), screenHeightRpx())
		minSize.value = Math.max(200, Math.round(screenShort * 0.2))
		maxSize.value = Math.max(minSize.value + 100, Math.round(screenShort * 0.95))
		if (frameSize.value > maxSize.value) frameSize.value = maxSize.value
		if (frameSize.value < minSize.value) frameSize.value = minSize.value
	}
})

function screenWidthRpx(){
	return Math.round(screenWidthPx / pxPerRpx)
}

function cameraLeftRpx(){
	return Math.round(cameraRect.value.left / pxPerRpx)
}

function cameraTopRpx(){
	return Math.round(cameraRect.value.top / pxPerRpx)
}

function cameraWidthRpx(){
	return Math.round(cameraRect.value.width / pxPerRpx)
}

function cameraHeightRpx(){
	return Math.round(cameraRect.value.height / pxPerRpx)
}

function onCameraError(e) {
	console.error('camera error', e)
	uni.showToast({ title: '相机初始化失败', icon: 'none' })
}
function close(){ uni.navigateBack() }

/* ---------- 取景框大小与手势/拖动状态 ---------- */
const frameSize = ref(640)        // 使用 rpx 单位数值
const minSize = ref(300)
const maxSize = ref(900)

const frameTop = ref(220)        // 顶部偏移（rpx）
const frameLeft = ref(0)         // 左偏移（rpx）

const frameStyle = computed(() => {
	return {
		width: frameSize.value + 'rpx',
		height: frameSize.value + 'rpx',
		left: frameLeft.value + 'rpx',
		top: frameTop.value + 'rpx',
		borderRadius: '12rpx',
		border: '6rpx solid rgba(255,255,255,0.95)',
		boxSizing: 'border-box',
		pointerEvents: 'none'
	}
})

// 遮罩样式（动态计算左右遮罩宽度）
const maskTopStyle = computed(() => ({ left: '0', right: '0', top: '0', height: frameTop.value + 'rpx', position: 'absolute' }))
const maskBottomStyle = computed(() => ({ left: '0', right: '0', bottom: '0', top: `calc(${frameTop.value}rpx + ${frameSize.value}rpx)`, position: 'absolute' }))
const maskLeftStyle = computed(() => ({ left: '0', top: frameTop.value + 'rpx', width: frameLeft.value + 'rpx', height: frameSize.value + 'rpx', position: 'absolute' }))
const maskRightStyle = computed(() => ({ right: '0', top: frameTop.value + 'rpx', width: `calc(100% - ${frameLeft.value + frameSize.value}rpx)`, height: frameSize.value + 'rpx', position: 'absolute' }))

function clampSize(v){ return Math.max(minSize.value, Math.min(maxSize.value, Math.round(v))) }
function clampLeft(v){
	// 限制在 camera 区域内（rpx）
	const camLeft = cameraLeftRpx()
	const camW = cameraWidthRpx()
	const maxLeft = camLeft + camW - frameSize.value
	return Math.max(camLeft, Math.min(maxLeft, Math.round(v)))
}
function clampTop(v){
	// 限制在 camera 区域内（rpx）
	const camTop = cameraTopRpx()
	const camH = cameraHeightRpx()
	const maxTop = camTop + camH - frameSize.value
	return Math.max(camTop, Math.min(maxTop, Math.round(v)))
}
// 把取景框在 camera 区域内居中（newSize 为 rpx）
function centerFrameInCamera(newSize){
	const camLeft = cameraLeftRpx()
	const camTop = cameraTopRpx()
	const camW = cameraWidthRpx()
	const camH = cameraHeightRpx()
	const left = Math.round(camLeft + (camW - newSize) / 2)
	const top = Math.round(camTop + (camH - newSize) / 2)
	frameLeft.value = clampLeft(left)
	frameTop.value = clampTop(top)
}

function setFrameSizeSmart(newSize){
	const size = clampSize(newSize)
	if (size === frameSize.value) return
	frameSize.value = size
	// 无条件居中到 camera 区域
	centerFrameInCamera(size)
}
function changeFrameSize(delta){
	setFrameSizeSmart(frameSize.value + delta)
}
function onSliderChange(e){
	const v = (e && (e.detail && e.detail.value)) || e.value || e
	setFrameSizeSmart(Number(v))
}

function screenHeightRpx(){
	return Math.round(screenHeightPx / pxPerRpx)
}

/* ---------- 捏合手势实现（双指缩放） ---------- */
let pinchStartDistance = 0
let pinchStartSize = 0

function getDistance(t1, t2){
	const dx = t2.clientX - t1.clientX
	const dy = t2.clientY - t1.clientY
	return Math.sqrt(dx*dx + dy*dy)
}

function onTouchStart(e){
	if (isPreviewing.value) return
	const touches = e.touches || e.changedTouches || []
	if (touches.length === 2){
		pinchStartDistance = getDistance(touches[0], touches[1])
		pinchStartSize = frameSize.value
	}
}

function onTouchMove(e){
	if (isPreviewing.value) return
	const touches = e.touches || e.changedTouches || []
    if (touches.length === 2 && pinchStartDistance > 0){
 		const d = getDistance(touches[0], touches[1])
 		const scale = d / pinchStartDistance
 		const newSize = clampSize(pinchStartSize * scale)
 		// 使用智能策略：缩小时居中，放大时保持中心
 		setFrameSizeSmart(newSize)
 	}
}

function onTouchEnd(e){
	if (isPreviewing.value) return
	const touches = e.touches || e.changedTouches || []
 	if (touches.length < 2) {
 		pinchStartDistance = 0
 		pinchStartSize = 0
 	}
}

/* ---------- 画布和裁剪相关 ---------- */
const canvasW = ref(0)
const canvasH = ref(0)
const canvasVisible = ref(false)
const canvasStyle = computed(() => ({
	width: canvasW.value + 'px',
	height: canvasH.value + 'px',
	// 不在视口显示但确保绘制可用：放到屏幕外并透明
	position: 'absolute',
	left: '-9999px',
	top: '-9999px',
	opacity: 0,
	display: canvasVisible.value ? 'block' : 'block'
}))

// 拍照预览控制
const capturedImage = ref('')
const isPreviewing = ref(false)
const processing = ref(false)
// 裁剪后预览控制
const croppedImage = ref('')
const isCroppedPreview = ref(false)

/* ---------- 拍照 -> 裁剪 -> 识别 ---------- */
async function capture(){
	if (!cameraCtx.value) return uni.showToast({ title: '相机不可用', icon: 'none' })
	cameraCtx.value.takePhoto({
		quality: 'high',
		success: async (res) => {
			const tempPath = res.tempImagePath
			if (!tempPath) return uni.showToast({ title: '拍照失败', icon: 'none' })
			// 显示预览，等待用户确认或重拍
			capturedImage.value = tempPath
			isPreviewing.value = true
		},
		fail: (err) => {
			console.error('takePhoto fail', err)
			uni.showToast({ title: '拍照失败', icon: 'none' })
		}
	})
}

// 用户选择重拍
function retake(){
	capturedImage.value = ''
	isPreviewing.value = false
}

// 用户确认：执行裁剪并调用识别
async function confirmCapture(){
	if (!capturedImage.value) return uni.showToast({ title: '无图片可识别', icon: 'none' })
	if (processing.value) return
	processing.value = true
	uni.showLoading({ title: '裁剪中...' })
	const tempPath = capturedImage.value
	try {
		const info = await new Promise((resolve, reject) => {
			uni.getImageInfo({ src: tempPath, success: resolve, fail: reject })
		})
		const imageW = info.width
		const imageH = info.height

		// 预览区域尺寸（px）使用 #camera 的真实宽高
		const previewW = cameraRect.value.width || screenWidthPx
		const previewH = cameraRect.value.height || screenHeightPx

		// 取景框在屏幕中的绝对位置（px）
		const leftPx = frameLeft.value * pxPerRpx
		const topPx = frameTop.value * pxPerRpx
		const boxWpx = frameSize.value * pxPerRpx
		const boxHpx = boxWpx

		// 取景框相对于 camera 预览的偏移（px）
		const relLeft = leftPx - cameraRect.value.left
		const relTop = topPx - cameraRect.value.top

		// 计算图片与预览的缩放（以预览宽度为基准）
		const scaleX = imageW / previewW
		const scaleY = imageH / previewH
		const scale = scaleX

		// 裁剪在原图上的区域（像素）
		let sx = Math.round(relLeft * scale)
		let sy = Math.round(relTop * scale)
		let sWidth = Math.round(boxWpx * scale)
		let sHeight = Math.round(boxHpx * scale)

		// 边界修正
		if (sx < 0) sx = 0
		if (sy < 0) sy = 0
		if (sx + sWidth > imageW) sWidth = imageW - sx
		if (sy + sHeight > imageH) sHeight = imageH - sy

		if (sWidth <= 0 || sHeight <= 0) {
			uni.hideLoading()
			uni.showToast({ title: '裁剪尺寸为 0，取消识别', icon: 'none' })
			processing.value = false
			return
		}

		canvasW.value = sWidth
		canvasH.value = sHeight
		canvasVisible.value = true
		await nextTick()
		await new Promise((r) => setTimeout(r, 80))

    const ctx = uni.createCanvasContext('cropCanvas')
        ctx.drawImage(tempPath, sx, sy, sWidth, sHeight, 0, 0, sWidth, sHeight)
        ctx.draw(false, () => {
          uni.canvasToTempFilePath({
            canvasId: 'cropCanvas',
            success: (res2) => {
              const cropPath = res2.tempFilePath
              
              // 1. 停止加载动画
              uni.hideLoading()
              processing.value = false
              
              // ============================================
              // 【核心修复】使用 getCurrentPages 获取通信通道
              // ============================================
              const pages = getCurrentPages();
              const currentWebview = pages[pages.length - 1];
              const eventChannel = currentWebview.getOpenerEventChannel();
              
              // 2. 发送图片给上一页 (identify.vue)
              eventChannel.emit('acceptImage', cropPath);
              
              // 3. 直接返回上一页
              uni.navigateBack();
            },
            fail: (err) => {
              uni.hideLoading()
              processing.value = false
              console.error('canvasToTempFilePath fail', err)
              uni.showToast({ title: '裁剪失败', icon: 'none' })
            }
          })
        })
	} catch (err) {
		uni.hideLoading()
		processing.value = false
		console.error('getImageInfo fail', err)
		uni.showToast({ title: '获取图片信息失败', icon: 'none' })
	}
}

// 用户从裁剪预览选择重拍：返回相机拍照状态
function retakeFromCropped(){
	croppedImage.value = ''
	isCroppedPreview.value = false
	isPreviewing.value = false
}

// 发送裁剪后的图片到识别接口
// camera.vue
// 在 camera.vue 的 <script setup> 里找到这个函数并替换

// 用户点击“识别”按钮（其实是确认使用这张图）
function sendForIdentify(){
    if (!croppedImage.value) return uni.showToast({ title: '无裁剪图片', icon: 'none' })
    
    // 【关键修改】不再直接识别，而是把图片传回给上一页 (identify.vue)
    // 1. 获取当前页面栈
    const pages = getCurrentPages();
    // 2. 获取当前页面实例 (camera页面)
    const currentInstance = pages[pages.length - 1];
    // 3. 获取事件通道 (用来和上一页通信)
    const eventChannel = currentInstance.getOpenerEventChannel();
    
    // 4. 发送图片路径，事件名叫 'acceptImage' (和 identify.vue 里监听的名字一致)
    eventChannel.emit('acceptImage', croppedImage.value);
    
    // 5. 关闭相机页，返回 identify 页
    uni.navigateBack();
}
</script>

<style scoped>
.page { position: relative; width: 100%; height: 100vh; background: #000; }
.camera { width: 100%; height: 100vh; }

/* 遮罩与取景框 */
.overlay { position: absolute; left:0; right:0; top:0; bottom:0; pointer-events: auto; }
.mask { position: absolute; background: rgba(0,0,0,0.55); }
.frame { position: absolute; box-sizing: border-box; pointer-events: none; }

/* 底部控制栏 */
.controls { position: absolute; left:0; right:0; bottom:36rpx; display:flex; align-items:center; justify-content: space-around; padding: 0 20rpx; pointer-events: auto; }
.btn { width: 160rpx; height: 88rpx; border-radius: 44rpx; color:#fff; border:none; background: rgba(0,0,0,0.45); }
.shutter { background: linear-gradient(90deg,#4dd396,#35c486); font-weight:700; }
.size-controls { display:flex; align-items:center; gap:12rpx; color:#fff; }
.small { width:72rpx; height:72rpx; border-radius:36rpx; background: rgba(255,255,255,0.12); color:#fff; border:none; }

.slider-wrap { position: absolute; left: 6%; right: 6%; bottom: 140rpx; }

/* 预览层 */
.frozen-camera { position: absolute; left: 0; top: 0; }
.preview-overlay { position: absolute; left: 0; right: 0; top: 0; bottom: 0; pointer-events: none; z-index: 9999; }
.preview-controls { position: absolute; left: 0; right: 0; bottom: 56rpx; display: flex; justify-content: center; gap: 40rpx; }
.preview-controls .btn { pointer-events: auto; }
.preview-controls .btn { width: 220rpx; height: 88rpx; }
</style>

