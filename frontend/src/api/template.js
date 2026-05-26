import request from './request'

// 获取模板列表
export function getTemplates() {
  return request.get('/templates')
}

// 创建模板
export function createTemplate(data) {
  return request.post('/templates', data)
}

// 从课程创建模板
export function createTemplateFromCourse(courseId, name, description = '') {
  return request.post(`/templates/from-course/${courseId}`, null, {
    params: { template_name: name, description }
  })
}

// 应用模板到课程
export function applyTemplate(templateId, courseId) {
  return request.post('/templates/apply', { template_id: templateId, course_id: courseId })
}

// 删除模板
export function deleteTemplate(id) {
  return request.delete(`/templates/${id}`)
}
