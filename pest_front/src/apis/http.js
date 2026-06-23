export { BASE_URL } from './config'

import { BASE_URL } from './config'
import { cloudFunctionRequest, shouldUseCloudProxy } from './cloud'

function requestInterceptor(options) {
  const token = uni.getStorageSync('token')
  if (token) {
    options.header = options.header || {}
    options.header.Authorization = `Bearer ${token}`
  }
  return options
}

function http(options) {
  const finalOptions = requestInterceptor({ ...options })

  return new Promise((resolve, reject) => {
    if (shouldUseCloudProxy()) {
      cloudFunctionRequest({
        url: finalOptions.url,
        method: finalOptions.method || 'GET',
        data: finalOptions.data,
        header: finalOptions.header || {},
        timeout: finalOptions.timeout || 120000
      }).then((res) => {
        if (res.statusCode === 200) {
          resolve(res.data)
        } else {
          reject(res)
        }
      }).catch(reject)
      return
    }

    uni.request({
      url: BASE_URL + finalOptions.url,
      method: finalOptions.method || 'GET',
      data: finalOptions.data || {},
      header: finalOptions.header || {},
      timeout: finalOptions.timeout || 120000,
      success: (res) => {
        if (res.statusCode === 200) {
          resolve(res.data)
        } else {
          reject(res)
        }
      },
      fail: reject
    })
  })
}

export default http
