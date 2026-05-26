import request from './request'

// 创建预警规则
export function createWarningRule(data) {
  return request.post('/warnings/rules', data)
}

// 获取课程预警规则
export function getCourseWarningRules(courseId) {
  return request.get(`/warnings/rules/course/${courseId}`)
}

// 更新预警规则
export function updateWarningRule(id, data) {
  return request.put(`/warnings/rules/${id}`, data)
}

// 删除预警规则
export function deleteWarningRule(id) {
  return request.delete(`/warnings/rules/${id}`)
}

// 执行预警检测
export function checkWarnings(courseId) {
  return request.post(`/warnings/check/${courseId}`)
}

// 获取预警记录
export function getWarningRecords(params) {
  return request.get('/warnings/records', { params })
}

// 处理预警记录
export function handleWarningRecord(id, data) {
  return request.put(`/warnings/records/${id}`, data)
}

// 成绩预测
export function predictGrades(courseId) {
  return request.post(`/warnings/predict/${courseId}`)
}

// 补发预警消息（教师/学生双端幂等）
export function resendWarningMessage(recordId) {
  return request.post(`/warnings/records/${recordId}/resend`)
}
