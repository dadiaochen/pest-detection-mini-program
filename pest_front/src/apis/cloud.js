import {
  BASE_URL,
  USE_CLOUD_FUNCTION_PROXY,
  CLOUD_ENV_ID,
  CLOUD_PROXY_FUNCTION_NAME,
  CLOUD_STORAGE_PREFIX
} from './config'

let cloudInitPromise = null
const imageTempFileCache = new Map()

function isWeixinMiniProgram() {
  return typeof wx !== 'undefined' &&
    !!wx.cloud &&
    typeof wx.cloud.init === 'function' &&
    typeof wx.cloud.callFunction === 'function' &&
    typeof wx.cloud.uploadFile === 'function' &&
    typeof wx.cloud.downloadFile === 'function'
}

function isPlaceholder(value) {
  if (!value) return true
  return /replace-with|your-cloudbase|your-cloud|your-function/i.test(String(value))
}

function getCloudProxyConfigError() {
  if (!shouldUseCloudProxy()) return ''

  if (isPlaceholder(CLOUD_ENV_ID)) {
    return 'CLOUD_ENV_ID is not configured'
  }

  if (isPlaceholder(CLOUD_PROXY_FUNCTION_NAME)) {
    return 'CLOUD_PROXY_FUNCTION_NAME is not configured'
  }

  return ''
}

function getFileExtension(pathOrName = '') {
  const match = String(pathOrName).toLowerCase().match(/\.([a-z0-9]+)(?:$|\?)/)
  return match ? match[1] : 'jpg'
}

function getCloudPath(filePath, prefix = 'uploads') {
  const ext = getFileExtension(filePath)
  const stamp = Date.now()
  const random = Math.random().toString(16).slice(2)
  return `${CLOUD_STORAGE_PREFIX}/${prefix}/${stamp}_${random}.${ext}`
}

function normalizeHeaders(headers = {}) {
  const normalized = {}
  Object.keys(headers || {}).forEach((key) => {
    const value = headers[key]
    if (value !== undefined && value !== null && value !== '') {
      normalized[key] = value
    }
  })
  return normalized
}

function normalizeFunctionResult(response = {}) {
  return response.result || response
}

function normalizeServicePath(inputPath = '/') {
  const raw = String(inputPath || '/').trim()
  if (!raw) return '/'

  if (/^https?:\/\//i.test(raw)) {
    const match = raw.match(/^https?:\/\/[^/]+(\/.*)?$/i)
    return match && match[1] ? match[1] : '/'
  }

  return raw.startsWith('/') ? raw : `/${raw}`
}

function getTempFilePathFromDownloadResult(result = {}) {
  return result.tempFilePath || result.filePath || ''
}

async function removeCloudFile(fileID) {
  return new Promise((resolve, reject) => {
    wx.cloud.deleteFile({
      fileList: [fileID],
      success: resolve,
      fail: reject
    })
  })
}

export async function downloadCloudFileToTemp(fileID, options = {}) {
  await initMiniProgramCloud()

  const tempFilePath = await new Promise((resolve, reject) => {
    wx.cloud.downloadFile({
      fileID,
      success: (res) => resolve(getTempFilePathFromDownloadResult(res)),
      fail: reject
    })
  })

  if (options.cleanupRemote) {
    try {
      await removeCloudFile(fileID)
    } catch (error) {
      console.warn('delete cloud temp file failed:', fileID, error)
    }
  }

  return tempFilePath
}

export function shouldUseCloudProxy() {
  return !!USE_CLOUD_FUNCTION_PROXY && isWeixinMiniProgram()
}

export async function initMiniProgramCloud() {
  if (!shouldUseCloudProxy()) return false

  const configError = getCloudProxyConfigError()
  if (configError) {
    throw new Error(configError)
  }

  if (!cloudInitPromise) {
    cloudInitPromise = Promise.resolve(wx.cloud.init({
      env: CLOUD_ENV_ID,
      traceUser: true
    }))
  }

  await cloudInitPromise
  return true
}

export async function uploadFileToCloud(filePath, options = {}) {
  await initMiniProgramCloud()

  const cloudPath = getCloudPath(filePath, options.prefix || 'uploads')

  return new Promise((resolve, reject) => {
    wx.cloud.uploadFile({
      cloudPath,
      filePath,
      success: resolve,
      fail: reject
    })
  })
}

export async function callCloudProxy(action, payload = {}) {
  await initMiniProgramCloud()

  return new Promise((resolve, reject) => {
    wx.cloud.callFunction({
      name: CLOUD_PROXY_FUNCTION_NAME,
      data: {
        action,
        ...payload
      },
      success: (res) => {
        const result = normalizeFunctionResult(res)
        if (result && result.ok === false) {
          const error = new Error(result.message || 'Cloud function request failed')
          Object.assign(error, result)
          reject(error)
          return
        }
        resolve(result)
      },
      fail: reject
    })
  })
}

export async function cloudFunctionRequest(options = {}) {
  const result = await callCloudProxy('request', {
    path: normalizeServicePath(options.path || options.url || '/'),
    method: options.method || 'GET',
    data: options.data,
    headers: normalizeHeaders(options.header || {}),
    timeout: options.timeout || 120000
  })

  return {
    statusCode: result.statusCode || 200,
    data: result.data,
    header: result.headers || {}
  }
}

export async function cloudFunctionUpload(action, options = {}) {
  const uploadResult = await uploadFileToCloud(options.filePath, {
    prefix: options.storagePrefix || 'uploads'
  })

  const result = await callCloudProxy(action, {
    fileID: uploadResult.fileID,
    headers: normalizeHeaders(options.header || {}),
    ...options.data
  })

  return {
    statusCode: result.statusCode || 200,
    data: result.data,
    header: result.headers || {}
  }
}

export async function resolveDisplayImage(imagePath, fallback = '') {
  if (!imagePath) return fallback

  const pathText = String(imagePath)
  if (
    pathText.startsWith('/static/') ||
    pathText.startsWith('wxfile://') ||
    pathText.startsWith('cloud://') ||
    pathText.startsWith('data:image') ||
    pathText.startsWith('blob:')
  ) {
    if (pathText.startsWith('cloud://')) {
      try {
        return await downloadCloudFileToTemp(pathText)
      } catch (error) {
        console.warn('download cloud image failed:', error)
        return fallback
      }
    }
    return pathText
  }

  if (!shouldUseCloudProxy()) {
    if (/^https?:\/\//i.test(pathText)) return pathText
    if (pathText.startsWith('/')) return `${BASE_URL}${pathText}`
    return `${BASE_URL}/${pathText}`
  }

  const normalizedPath = normalizeServicePath(pathText)
  if (imageTempFileCache.has(normalizedPath)) {
    return imageTempFileCache.get(normalizedPath)
  }

  try {
    const result = await callCloudProxy('fetchImage', {
      path: normalizedPath
    })

    if (result.fileID) {
      const tempFilePath = await downloadCloudFileToTemp(result.fileID)
      imageTempFileCache.set(normalizedPath, tempFilePath)
      return tempFilePath
    }
  } catch (error) {
    console.warn('resolveDisplayImage failed:', normalizedPath, error)
  }

  return fallback
}
