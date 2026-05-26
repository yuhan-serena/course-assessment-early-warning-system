import request from './request'

// 教师对学生评语：新增
export function createEvaluation(data) {
  return request.post('/evaluations', data)
}

// 课程内单生评语列表（最新+历史）
export function getCourseStudentEvaluations(courseId, studentId) {
  return request.get(`/evaluations/course/${courseId}/student/${studentId}`)
}

// 学生维度：拉取自己收到的全部评语（每门课最新一条）
export function getStudentEvaluations(studentId, courseId) {
  const params = courseId ? { course_id: courseId } : {}
  return request.get(`/evaluations/student/${studentId}`, { params })
}

// 删除评语
export function deleteEvaluation(id) {
  return request.delete(`/evaluations/${id}`)
}
