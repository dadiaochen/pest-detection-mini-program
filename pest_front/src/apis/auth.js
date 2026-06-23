import http from './http'
import { BASE_URL } from './config'
import { cloudFunctionUpload, shouldUseCloudProxy } from './cloud'

export function login(request) {
  return http({
    url: '/api/auth/login',
    method: 'POST',
    data: request
  })
}

export function register(request) {
  return http({
    url: '/api/auth/register',
    method: 'POST',
    data: request
  })
}

export function uploadAvatar(filePath, userName) {
  if (shouldUseCloudProxy()) {
    const token = uni.getStorageSync('token')
    const headers = {}
    if (token) {
      headers.Authorization = `Bearer ${token}`
    }

    return cloudFunctionUpload('uploadAvatar', {
      filePath,
      storagePrefix: 'uploads/avatar',
      data: { userName },
      header: headers
    }).then((res) => {
      try {
        const data = typeof res.data === 'string' ? JSON.parse(res.data) : res.data
        if (res.statusCode === 200) {
          return data
        }
        throw { statusCode: res.statusCode, data }
      } catch (error) {
        if (res.statusCode === 200) return res.data
        throw res
      }
    })
  }

  return new Promise((resolve, reject) => {
    const token = uni.getStorageSync('token')
    const headers = {}
    if (token) {
      headers.Authorization = `Bearer ${token}`
    }

    uni.uploadFile({
      url: BASE_URL + '/api/auth/uploadavatar',
      filePath,
      name: 'image',
      formData: { userName },
      header: headers,
      success: (res) => {
        try {
          const data = JSON.parse(res.data)
          if (res.statusCode === 200) {
            resolve(data)
          } else {
            reject({ statusCode: res.statusCode, data })
          }
        } catch (error) {
          if (res.statusCode === 200) resolve(res.data)
          else reject(res)
        }
      },
      fail: reject
    })
  })
}

export function updateByUser(userId, username, password) {
  const body = `userId=${userId}&username=${encodeURIComponent(username || '')}&password=${encodeURIComponent(password || '')}`
  return http({
    url: '/api/auth/updatebyuser',
    method: 'POST',
    data: body,
    header: {
      'Content-Type': 'application/x-www-form-urlencoded'
    }
  })
}

export default {
  login,
  register,
  uploadAvatar,
  updateByUser
}
