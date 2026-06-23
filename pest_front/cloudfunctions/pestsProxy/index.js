const cloud = require('wx-server-sdk')
const crypto = require('crypto')
const http = require('http')
const https = require('https')
const path = require('path')

cloud.init({ env: cloud.DYNAMIC_CURRENT_ENV })

const SERVER_BASE_URL = process.env.PESTS_SERVER_BASE_URL || 'http://175.178.7.65'
const DEFAULT_TIMEOUT = 120000

function getHttpClient(targetUrl) {
  return targetUrl.startsWith('https://') ? https : http
}

function normalizeHeaders(headers = {}) {
  const normalized = {}
  Object.keys(headers || {}).forEach((key) => {
    const value = headers[key]
    if (value === undefined || value === null || value === '') {
      return
    }

    const lowerKey = key.toLowerCase()
    if (['host', 'content-length'].includes(lowerKey)) {
      return
    }

    normalized[key] = value
  })
  return normalized
}

function buildTargetUrl(inputPath = '/', queryData) {
  const rawPath = String(inputPath || '/').trim()
  const targetUrl = /^https?:\/\//i.test(rawPath)
    ? new URL(rawPath)
    : new URL(rawPath.startsWith('/') ? rawPath : `/${rawPath}`, SERVER_BASE_URL)

  if (queryData && typeof queryData === 'object') {
    Object.keys(queryData).forEach((key) => {
      const value = queryData[key]
      if (value === undefined || value === null || value === '') return
      targetUrl.searchParams.set(key, value)
    })
  }

  return targetUrl
}

function getResponseContentType(headers = {}) {
  return headers['content-type'] || headers['Content-Type'] || ''
}

function parseResponseBody(buffer, contentType = '') {
  const text = buffer.toString('utf8')
  if (/application\/json|application\/problem\+json/i.test(contentType)) {
    try {
      return JSON.parse(text)
    } catch (error) {
      return text
    }
  }
  return text
}

function requestBuffer({ targetUrl, method = 'GET', headers = {}, body, timeout = DEFAULT_TIMEOUT }) {
  const client = getHttpClient(targetUrl.toString())

  return new Promise((resolve, reject) => {
    const req = client.request(targetUrl, {
      method,
      headers,
      timeout
    }, (res) => {
      const chunks = []
      res.on('data', (chunk) => chunks.push(chunk))
      res.on('end', () => {
        resolve({
          statusCode: res.statusCode || 500,
          headers: res.headers || {},
          buffer: Buffer.concat(chunks)
        })
      })
    })

    req.on('timeout', () => {
      req.destroy(new Error(`Request timeout after ${timeout}ms`))
    })
    req.on('error', reject)

    if (body !== undefined && body !== null) {
      req.write(body)
    }
    req.end()
  })
}

function buildRequestBody(data, headers, method) {
  const upperMethod = String(method || 'GET').toUpperCase()
  if (['GET', 'HEAD'].includes(upperMethod)) {
    return undefined
  }

  if (data === undefined || data === null) {
    return undefined
  }

  const contentType = getResponseContentType(headers).toLowerCase()
  if (Buffer.isBuffer(data)) {
    return data
  }

  if (typeof data === 'string') {
    return data
  }

  if (contentType.includes('application/x-www-form-urlencoded')) {
    return new URLSearchParams(data).toString()
  }

  if (!headers['Content-Type'] && !headers['content-type']) {
    headers['Content-Type'] = 'application/json'
  }

  return JSON.stringify(data)
}

function buildMultipartBody({ fields = {}, fileFieldName = 'file', fileName, fileBuffer, fileType }) {
  const boundary = `----pests-${Date.now()}-${Math.random().toString(16).slice(2)}`
  const lineBreak = '\r\n'
  const chunks = []

  Object.keys(fields || {}).forEach((key) => {
    chunks.push(Buffer.from(`--${boundary}${lineBreak}`))
    chunks.push(Buffer.from(`Content-Disposition: form-data; name="${key}"${lineBreak}${lineBreak}`))
    chunks.push(Buffer.from(String(fields[key])))
    chunks.push(Buffer.from(lineBreak))
  })

  chunks.push(Buffer.from(`--${boundary}${lineBreak}`))
  chunks.push(Buffer.from(`Content-Disposition: form-data; name="${fileFieldName}"; filename="${fileName}"${lineBreak}`))
  chunks.push(Buffer.from(`Content-Type: ${fileType}${lineBreak}${lineBreak}`))
  chunks.push(fileBuffer)
  chunks.push(Buffer.from(lineBreak))
  chunks.push(Buffer.from(`--${boundary}--${lineBreak}`))

  return {
    body: Buffer.concat(chunks),
    contentType: `multipart/form-data; boundary=${boundary}`
  }
}

function getMimeTypeByExtension(fileName = '') {
  const ext = path.extname(fileName).toLowerCase()
  const mimeMap = {
    '.jpg': 'image/jpeg',
    '.jpeg': 'image/jpeg',
    '.png': 'image/png',
    '.webp': 'image/webp',
    '.gif': 'image/gif',
    '.bmp': 'image/bmp'
  }
  return mimeMap[ext] || 'application/octet-stream'
}

function getCloudFileName(fileID = '', fallback = 'upload.jpg') {
  const normalized = String(fileID || '').replace(/\\/g, '/')
  const segments = normalized.split('/')
  return segments[segments.length - 1] || fallback
}

function guessExtensionFromContentType(contentType = '', fallback = '.jpg') {
  const type = String(contentType).toLowerCase()
  if (type.includes('png')) return '.png'
  if (type.includes('webp')) return '.webp'
  if (type.includes('gif')) return '.gif'
  if (type.includes('bmp')) return '.bmp'
  return fallback
}

function decodeDataUrl(dataUrl = '') {
  const match = String(dataUrl).match(/^data:(.+?);base64,(.+)$/)
  if (!match) {
    throw new Error('Invalid data URL received from preprocess service')
  }

  return {
    contentType: match[1],
    buffer: Buffer.from(match[2], 'base64')
  }
}

function buildCloudCachePath(prefix, key, contentType = '', fallbackName = 'image.jpg') {
  const hash = crypto.createHash('md5').update(key).digest('hex')
  const fallbackExt = path.extname(fallbackName) || '.jpg'
  const ext = guessExtensionFromContentType(contentType, fallbackExt)
  return `pests/cache/${prefix}/${hash}${ext}`
}

async function downloadCloudFile(fileID) {
  const result = await cloud.downloadFile({ fileID })
  return result.fileContent
}

async function deleteCloudFileSafe(fileID) {
  if (!fileID) return
  try {
    await cloud.deleteFile({
      fileList: [fileID]
    })
  } catch (error) {
    console.warn('deleteCloudFileSafe failed:', fileID, error)
  }
}

async function uploadBufferToCloud(cloudPath, fileContent) {
  const result = await cloud.uploadFile({
    cloudPath,
    fileContent
  })
  return result.fileID
}

async function proxyRequest(event) {
  const method = String(event.method || 'GET').toUpperCase()
  const headers = normalizeHeaders(event.headers || {})
  const queryData = ['GET', 'HEAD'].includes(method) ? event.data : undefined
  const targetUrl = buildTargetUrl(event.path || event.url || '/', queryData)
  const body = buildRequestBody(event.data, headers, method)

  const response = await requestBuffer({
    targetUrl,
    method,
    headers,
    body,
    timeout: event.timeout || DEFAULT_TIMEOUT
  })

  return {
    ok: response.statusCode >= 200 && response.statusCode < 300,
    statusCode: response.statusCode,
    headers: response.headers,
    data: parseResponseBody(response.buffer, getResponseContentType(response.headers)),
    message: response.statusCode >= 200 && response.statusCode < 300 ? 'ok' : 'Backend request failed'
  }
}

async function proxyMultipartUpload({
  targetPath,
  fileID,
  fileFieldName,
  fields,
  headers,
  timeout
}) {
  let fileBuffer
  try {
    fileBuffer = await downloadCloudFile(fileID)
    const fileName = getCloudFileName(fileID)
    const multipart = buildMultipartBody({
      fields,
      fileFieldName,
      fileName,
      fileBuffer,
      fileType: getMimeTypeByExtension(fileName)
    })

    const mergedHeaders = normalizeHeaders({
      ...headers,
      'Content-Type': multipart.contentType
    })

    const response = await requestBuffer({
      targetUrl: buildTargetUrl(targetPath),
      method: 'POST',
      headers: mergedHeaders,
      body: multipart.body,
      timeout: timeout || DEFAULT_TIMEOUT
    })

    return {
      ok: response.statusCode >= 200 && response.statusCode < 300,
      statusCode: response.statusCode,
      headers: response.headers,
      data: parseResponseBody(response.buffer, getResponseContentType(response.headers)),
      message: response.statusCode >= 200 && response.statusCode < 300 ? 'ok' : 'Backend upload failed'
    }
  } finally {
    await deleteCloudFileSafe(fileID)
  }
}

async function handlePreprocessImage(event) {
  const response = await proxyMultipartUpload({
    targetPath: '/api/preprocess/image',
    fileID: event.fileID,
    fileFieldName: 'file',
    fields: {},
    headers: event.headers || {},
    timeout: event.timeout
  })

  if (!response.ok) {
    return response
  }

  const { buffer } = decodeDataUrl(response.data)
  const cloudPath = `pests/temp/preprocess/${Date.now()}_${Math.random().toString(16).slice(2)}.jpg`
  const fileID = await uploadBufferToCloud(cloudPath, buffer)

  return {
    ok: true,
    statusCode: 200,
    data: { fileID },
    headers: response.headers,
    message: 'ok'
  }
}

async function handleIdentifyPest(event) {
  return proxyMultipartUpload({
    targetPath: '/api/identify',
    fileID: event.fileID,
    fileFieldName: 'file',
    fields: {
      algorithm: event.algorithm || 'yolov8'
    },
    headers: event.headers || {},
    timeout: event.timeout
  })
}

async function handleUploadAvatar(event) {
  return proxyMultipartUpload({
    targetPath: '/api/auth/uploadavatar',
    fileID: event.fileID,
    fileFieldName: 'image',
    fields: {
      userName: event.userName || ''
    },
    headers: event.headers || {},
    timeout: event.timeout
  })
}

async function handleFetchImage(event) {
  const imagePath = event.path || event.url
  const targetUrl = buildTargetUrl(imagePath || '/')
  const response = await requestBuffer({
    targetUrl,
    method: 'GET',
    headers: normalizeHeaders(event.headers || {}),
    timeout: event.timeout || DEFAULT_TIMEOUT
  })

  if (!(response.statusCode >= 200 && response.statusCode < 300)) {
    return {
      ok: false,
      statusCode: response.statusCode,
      headers: response.headers,
      data: parseResponseBody(response.buffer, getResponseContentType(response.headers)),
      message: 'Fetch image failed'
    }
  }

  const contentType = getResponseContentType(response.headers) || 'image/jpeg'
  const cloudPath = buildCloudCachePath(
    'images',
    targetUrl.toString(),
    contentType,
    path.basename(targetUrl.pathname || 'image.jpg')
  )

  const fileID = await uploadBufferToCloud(cloudPath, response.buffer)

  return {
    ok: true,
    statusCode: 200,
    headers: response.headers,
    fileID,
    message: 'ok'
  }
}

exports.main = async (event) => {
  try {
    switch (event.action) {
      case 'request':
        return await proxyRequest(event)
      case 'preprocessImage':
        return await handlePreprocessImage(event)
      case 'identifyPest':
        return await handleIdentifyPest(event)
      case 'uploadAvatar':
        return await handleUploadAvatar(event)
      case 'fetchImage':
        return await handleFetchImage(event)
      default:
        return {
          ok: false,
          statusCode: 400,
          message: `Unsupported action: ${event.action || 'unknown'}`
        }
    }
  } catch (error) {
    console.error('pestsProxy error:', error)
    return {
      ok: false,
      statusCode: 500,
      message: error && error.message ? error.message : 'Cloud function execution failed'
    }
  }
}
