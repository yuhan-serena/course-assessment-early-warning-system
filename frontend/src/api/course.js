import request from './request'

// 获取课程列表
export function getCourses(params) {
  return request.get('/courses', { params })
}

// 获取课程详情
export function getCourseDetail(id) {
  return request.get(`/courses/${id}`)
}

// 创建课程
export function createCourse(data) {
  return request.post('/courses', data)
}

// 更新课程
export function updateCourse(id, data) {
  return request.put(`/courses/${id}`, data)
}

// 删除课程
export function deleteCourse(id) {
  return request.delete(`/courses/${id}`)
}

// 获取课程学生列表
export function getCourseStudents(courseId, params) {
  return request.get(`/courses/${courseId}/students`, { params })
}
