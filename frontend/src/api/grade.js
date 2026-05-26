import request from './request'

// 批量录入成绩
export function batchCreateGrades(data) {
  return request.post('/grades/batch', data)
}

// 更新成绩
export function updateGrade(id, data) {
  return request.put(`/grades/${id}`, data)
}

// 获取课程所有成绩
export function getCourseGrades(courseId, params) {
  return request.get(`/grades/course/${courseId}`, { params })
}

// 获取学生课程成绩
export function getStudentCourseGrades(studentId, courseId) {
  return request.get(`/grades/student/${studentId}/course/${courseId}`)
}

// 导出成绩（支持班级/预警状态过滤、是否含评语和备注）
export function exportGrades(courseId, params = {}) {
  return request.get(`/grades/export/${courseId}`, {
    params,
    responseType: 'blob'
  })
}

// 获取课程内学生所属班级集合
export function getCourseClassNames(courseId) {
  return request.get(`/grades/course/${courseId}/class-names`)
}

// 成绩转换
export function convertGrade(score, toType) {
  return request.post('/grades/convert', null, {
    params: { score, to_type: toType }
  })
}
