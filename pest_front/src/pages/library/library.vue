<template>
  <view class="library-container">
  <!-- 自定义导航栏组件 -->
  <CustomNavbar title="知识库" color="#222" bgColor="#fff" :flat="true" />
    <!-- 搜索栏（吸顶） -->
    <view :class="{ 'search-bar': true, 'search-bar--flat': searching || (search && search.trim().length > 0) }">
      <uni-search-bar 
        v-model="search"
        placeholder="搜索" 
        clearButton="auto" 
        cancelButton="none" 
        @confirm="doSearch"
        @input="onInput"
        @clear="onClear"
        @cancel="onCancel"
      />
    </view>

    <!-- 搜索结果列表 -->
    <view class="search-results" v-if="searchResults.length || searching">
      <view class="search-loading" v-if="searching">搜索中...</view>
      <view class="search-item" v-for="item in searchResults" :key="item.id" @click="goToDetailById(item.id)">
        {{ item.name }}
      </view>
    </view>

  <!-- 无结果提示：当关键字非空、非搜索状态且结果为空时显示 -->
  <view class="search-empty" v-if="!searching && searchResults.length === 0 && (search && search.trim().length > 0)">未找到相关害虫，换个关键词试试</view>

  <!-- 仅在未搜索且未输入关键词时显示面包屑和分类树 -->
  <template v-if="!searching && searchResults.length === 0 && (!search || search.trim().length === 0)">
    <!-- 如果加载出错，显示页面内提示并提供重试 -->
    <view class="tree-error" v-if="treeLoadError">
      <uni-icons type="refreshempty" size="48" color="#999" @click="retryLoadTree" />
      <text class="tree-error-text">分类数据加载失败，点击图标重试</text>
    </view>

    <!-- 如果正在加载，显示占位或 loading 文案 -->
    <view class="tree-loading" v-else-if="treeLoading">加载中...</view>

    <!-- 正常有数据时显示面包屑和树 -->
    <template v-else>
      <Breadcrumb v-if="categories && categories.length" :breadcrumbs="breadcrumbs" @breadcrumbClick="onBreadcrumbClick" />
      <CategoryTree v-if="categories && categories.length" :currentTree="currentTree" :parentMap="parentMap" @nodeClick="onNodeClick" />
    </template>
  </template>
  </view>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount } from 'vue'
import CustomNavbar from '@/components/CustomNavbar.vue'
import Breadcrumb from './components/Breadcrumb.vue'
import CategoryTree from './components/CategoryTree.vue'
import { getTree, getPestDetail, searchPestIds } from '@/apis/knowledge.js'

const search = ref('')

// 搜索相关状态
const searchResults = ref([]) // { id, name }
const searching = ref(false)

// 防抖相关
const debounceDelay = 400 // ms
let debounceTimer = null

function onInput() {
  // 只在输入停止后触发搜索
  if (debounceTimer) clearTimeout(debounceTimer)
  debounceTimer = setTimeout(() => {
    debounceTimer = null
    doSearch()
  }, debounceDelay)
}

// 搜索栏事件
function onClear() {
  search.value = ''
  searchResults.value = []
  if (debounceTimer) {
    clearTimeout(debounceTimer)
    debounceTimer = null
  }
}
function onCancel() {
  search.value = ''
  searchResults.value = []
  if (debounceTimer) {
    clearTimeout(debounceTimer)
    debounceTimer = null
  }
}
const categories = ref([])

// 分类加载状态
const treeLoadError = ref(false)
const treeLoading = ref(false)

// 树形结构和面包屑导航逻辑
const breadcrumbs = ref([])
const currentTree = ref(categories.value)

// 用 Map 存储父节点关系，避免循环引用
const parentMap = new Map()
function buildParentMap(nodes, parent = null) {
  nodes.forEach(n => {
    parentMap.set(n, parent)
    if (n.children) buildParentMap(n.children, n)
  })
}
buildParentMap(categories.value)

async function onNodeClick(node) {
  if (node.level === 'species') {
    // 假定节点的标识字段为 id（若为其他字段请修改此处）
    const speciesId = node.id
    if (!speciesId) {
      uni.showToast({ title: '未找到物种 ID', icon: 'none' })
      return
    }

    uni.showLoading({ title: '加载中...' })
    try {
      const res = await getPestDetail(speciesId)
      uni.hideLoading()
      const data = res && res.data ? res.data : res
      if (data) {
        // 使用 detail 页支持的 data 参数传递完整对象（已在 detail.vue 解析）
        uni.navigateTo({
          url: `/subpkg/detail/detail?data=${encodeURIComponent(JSON.stringify(data))}`
        })
      } else {
        uni.showToast({ title: '未获取到害虫详情', icon: 'none' })
      }
    } catch (e) {
      uni.hideLoading()
      uni.showToast({ title: '获取害虫详情失败', icon: 'none' })
      // 可选：在失败时仍然导航到详情页并传入基础节点数据
      // uni.navigateTo({ url: `/subpkg/detail/detail?pest=${encodeURIComponent(JSON.stringify(node))}` })
    }

    return
  }

  if (node.children) {
    node.open = !node.open
    // 只展开当前点击项，收起同级其他项
    const siblings = parentMap.get(node) ? parentMap.get(node).children : categories.value
    siblings.forEach(n => {
      if (n !== node && n.open) n.open = false
    })
    updateBreadcrumbs(node)
    currentTree.value = node.children
  } else {
    updateBreadcrumbs(node)
    currentTree.value = []
  }
}

function updateBreadcrumbs(node) {
  const path = []
  let cur = node
  while (cur) {
    path.unshift({ name: cur.name, node: cur })
    cur = parentMap.get(cur)
  }
  breadcrumbs.value = path
}

function onBreadcrumbClick(idx) {
  if (idx === 0) {
    breadcrumbs.value = []
    currentTree.value = categories.value
    closeAll(categories.value)
  } else {
    const node = breadcrumbs.value[idx].node
    currentTree.value = node.children || []
    breadcrumbs.value = breadcrumbs.value.slice(0, idx + 1)
    if (currentTree.value) currentTree.value.forEach(n => n.open = false)
  }
}

function doSearch() {
  const kw = (search.value || '').trim()
  if (!kw) {
    searchResults.value = []
    return
  }
  searching.value = true
  searchResults.value = []
  // 先请求 id 列表
  searchPestIds(kw).then(res => {
    const ids = res && res.data ? res.data : res
    if (!ids || !Array.isArray(ids) || ids.length === 0) {
      searchResults.value = []
      return
    }
    // 并行拉取详情并缓存名称（将 detail 一并保存，后续点击可直接复用）
    return Promise.all(ids.map(id => getPestDetail(id).then(r => {
      const d = r && r.data ? r.data : r
      return { id, name: d && (d.name || d.speciesName) ? (d.name || d.speciesName) : `害虫 ${id}`, detail: d }
    }).catch(() => ({ id, name: `害虫 ${id}`, detail: null }))))
  }).then(list => {
    if (Array.isArray(list)) searchResults.value = list
  }).catch(() => {
  }).finally(() => {
    searching.value = false
  })
}

// 根据 id 跳转到详情页（同 onNodeClick 的处理）
async function goToDetailById(id) {
  if (!id) return
  // 优先使用搜到的缓存详情
  const cached = searchResults.value.find(s => s.id === id && s.detail)
  if (cached && cached.detail) {
    uni.navigateTo({ url: `/subpkg/detail/detail?data=${encodeURIComponent(JSON.stringify(cached.detail))}` })
    return
  }
  uni.showLoading({ title: '加载中...' })
  try {
    const res = await getPestDetail(id)
    uni.hideLoading()
    const data = res && res.data ? res.data : res
    if (data) {
      // 将详情写入缓存（如果列表中存在对应项）
      const idx = searchResults.value.findIndex(s => s.id === id)
      if (idx >= 0) searchResults.value[idx].detail = data
      uni.navigateTo({ url: `/subpkg/detail/detail?data=${encodeURIComponent(JSON.stringify(data))}` })
    } else {
      uni.showToast({ title: '未获取到害虫详情', icon: 'none' })
    }
  } catch (e) {
    uni.hideLoading()
    uni.showToast({ title: '获取害虫详情失败', icon: 'none' })
  }
}

function initTreeOpen(nodes) {
  nodes.forEach(n => {
    n.open = false
    if (n.children) initTreeOpen(n.children)
  })
}

function closeAll(nodes) {
  nodes.forEach(n => {
    n.open = false
    if (n.children) closeAll(n.children)
  })
}

const getTreeData = async () => {
  treeLoadError.value = false
  treeLoading.value = true
  try {
    const res = await getTree()
    initTreeOpen(res.data)
    categories.value = res.data
    buildParentMap(categories.value)
    currentTree.value = categories.value
  } catch (e) {
    treeLoadError.value = true
    // 在页面中显示错误，不使用 toast 弹窗
  } finally {
    treeLoading.value = false
  }
}

function retryLoadTree() {
  getTreeData()
}

onMounted(() => {
  getTreeData()
})

onBeforeUnmount(() => {
  if (debounceTimer) {
    clearTimeout(debounceTimer)
    debounceTimer = null
  }
})

</script>

<style scoped>
.library-container {
  min-height: 100vh;
  background: #f8f8f8;
  padding: 0 0 32px 0;
}
.search-bar {
  position: sticky;
  top: 0;
  background: #fff;
  z-index: 10;
  padding: 8px 16px 8px 16px;
  box-shadow: none; /* 去除阴影，和导航栏连成一体 */
}
.search-bar--flat {
  box-shadow: none;
  padding-bottom: 10;
}

/* 当搜索栏处于平铺状态时，去除搜索结果容器的顶部边线，消除与第一个结果之间的线 */
.search-bar--flat + .search-results {
  border-top: none;
}
::v-deep .uni-searchbar {
  background: #f7f7f7;
  border-radius: 10px;
  height: 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
}
::v-deep .uni-searchbar__box {
  background: #fff;
  height: 36px;
  font-size: 15px;
  box-shadow: none; /* 确保搜索组件内部没有额外阴影 */
}
/* 平铺状态下只保留上方圆角，使结果与搜索框无缝连接 */
.search-bar--flat ::v-deep .uni-searchbar__box {
  border-radius: 10px 10px 0 0;
  transition: box-shadow 160ms ease, border-radius 160ms ease;
}

/* 默认情况下搜索框为全圆角 */
.search-bar ::v-deep .uni-searchbar__box {
  border-radius: 10px;
  transition: box-shadow 160ms ease, border-radius 160ms ease;
}
::v-deep .uni-searchbar__input {
  color: #666;
  font-size: 15px;
}
::v-deep .uni-searchbar__icon-search {
  color: #bbb;
  font-size: 18px;
}
::v-deep .uni-searchbar__clear {
  color: #bbb;
}
::v-deep .uni-searchbar__cancel {
  color: #666;
  font-size: 16px;
  margin-left: 8px;
}

.search-results {
  background: #fff;
  padding: 8px 16px;
  margin-top: 0; /* 清除与搜索栏的间隙 */
  border-top: 1px solid #f0f0f0; /* 顶部边线，和搜索框视觉连接 */
}
.search-results {
  border-radius: 0 0 10px 10px; /* 与搜索框的下边保持圆角 */
}
.search-item {
  padding: 10px 0;
  border-bottom: 1px solid #f0f0f0;
  color: #333;
}
.search-item:last-child { border-bottom: none }
.search-loading { color: #888; padding: 8px 0 }
.search-empty { color: #999; padding: 12px 16px; text-align: center }

.tree-error, .tree-loading {
  background: transparent;
  padding: 24px 16px;
  text-align: center;
  color: #999;
}
.tree-error {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  /* 预估可用高度，确保错误盒子出现在页面中部，如需微调可改 220px */
  min-height: calc(100vh - 220px);
  box-sizing: border-box;
}
.tree-error ::v-deep .uni-icons {
  display: block;
  margin: 0 auto 12px auto;
}
.tree-error-text {
  display: block;
  color: #777;
  font-size: 14px;
  margin-bottom: 12px;
}
.tree-error ::v-deep .uni-icons {
  cursor: pointer;
  transition: opacity 140ms ease, transform 140ms ease;
}
.tree-error ::v-deep .uni-icons:active {
  opacity: 0.7;
  transform: scale(0.98);
}
</style>
