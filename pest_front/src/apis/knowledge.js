import http from './http';

export function getTree() {
  return http({
    url: '/api/knowledge/tree',
    method: 'GET'
  });
}

export function getPestDetail(speciesId) {
    return http({
        url: `/api/knowledge/detail/${speciesId}`,
        method: 'GET'
    })
}

export function searchPestIds(keyword) {
  return http({
    url: `/api/knowledge/search?keyword=${encodeURIComponent(keyword)}`,
    method: 'GET'
  })
}