import request from './request'

// 获取课程考核项目
export function getCourseAssessments(courseId) {
  return request.get(`/assessments/course/${courseId}`)
}

// 创建考核项目
export function createAssessment(data) {
  return request.post('/assessments', data)
}

// 批量创建考核项目
export function batchCreateAssessments(data) {
  return request.post('/assessments/batch', data)
}

// 更新考核项目
export function updateAssessment(id, data) {
  return request.put(`/assessments/${id}`, data)
}

// 删除考核项目
export function deleteAssessment(id) {
  return request.delete(`/assessments/${id}`)
}
