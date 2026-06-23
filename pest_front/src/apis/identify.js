import { BASE_URL } from './http'
import { cloudFunctionUpload, downloadCloudFileToTemp, shouldUseCloudProxy } from './cloud'

function parseUploadResponse(response, parser = 'json') {
  const payload = response.data
  if (parser === 'text') {
    return payload
  }
  return typeof payload === 'string' ? JSON.parse(payload) : payload
}

export function preprocessImage(imagePath) {
  if (shouldUseCloudProxy()) {
    return cloudFunctionUpload('preprocessImage', {
      filePath: imagePath,
      storagePrefix: 'uploads/preprocess'
    }).then((response) => {
      if (response.statusCode === 200 && response.data?.fileID) {
        return downloadCloudFileToTemp(response.data.fileID, {
          cleanupRemote: true
        }).then((tempFilePath) => ({ tempFilePath }))
      }
      if (response.statusCode === 200) {
        return response.data
      }
      throw {
        statusCode: response.statusCode,
        data: response.data
      }
    })
  }

  return new Promise((resolve, reject) => {
    uni.uploadFile({
      url: BASE_URL + '/api/preprocess/image',
      filePath: imagePath,
      name: 'file',
      timeout: 120000,
      success: (res) => {
        if (res.statusCode === 200) {
          resolve(res.data)
        } else {
          reject({
            statusCode: res.statusCode,
            data: res.data
          })
        }
      },
      fail: reject
    })
  })
}

export function identifyPest(imagePath, algorithm) {
  if (shouldUseCloudProxy()) {
    const token = uni.getStorageSync('token')
    return cloudFunctionUpload('identifyPest', {
      filePath: imagePath,
      storagePrefix: 'uploads/identify',
      data: {
        algorithm
      },
      header: token ? { Authorization: `Bearer ${token}` } : {}
    }).then((response) => {
      const data = parseUploadResponse(response)
      if (response.statusCode === 200) {
        return data
      }
      throw {
        statusCode: response.statusCode,
        data
      }
    })
  }

  return new Promise((resolve, reject) => {
    const token = uni.getStorageSync('token')
    uni.uploadFile({
      url: BASE_URL + '/api/identify',
      filePath: imagePath,
      name: 'file',
      timeout: 120000,
      formData: {
        algorithm
      },
      header: token ? { Authorization: `Bearer ${token}` } : {},
      success: (uploadRes) => {
        try {
          const data = parseUploadResponse(uploadRes)
          if (uploadRes.statusCode === 200) {
            resolve(data)
          } else {
            reject({ statusCode: uploadRes.statusCode, data })
          }
        } catch (err) {
          reject(err)
        }
      },
      fail: reject
    })
  })
}
