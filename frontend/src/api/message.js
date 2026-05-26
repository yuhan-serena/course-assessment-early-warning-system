import request from './request'

// 获取消息列表
export function getMessages(params) {
  return request({
    url: '/messages/',
    method: 'get',
    params
  })
}

// 标记消息为已读
export function markMessageRead(id) {
  return request({
    url: `/messages/${id}/read`,
    method: 'put'
  })
}

// 全部标记为已读
export function markAllRead() {
  return request({
    url: '/messages/read-all',
    method: 'put'
  })
}

// 获取未读数量
export function getUnreadCount() {
  return request({
    url: '/messages/unread-count',
    method: 'get'
  })
}

// 教师发布通知
export function publishNotice(data) {
  return request({
    url: '/messages/publish',
    method: 'post',
    data
  })
}

// 教师查看自己发布过的通知（聚合维度）
export function getPublishedNotices() {
  return request({
    url: '/messages/published',
    method: 'get'
  })
}
