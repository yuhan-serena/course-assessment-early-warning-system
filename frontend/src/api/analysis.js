import request from './request'

// 获取成绩分布
export function getGradeDistribution(courseId) {
  return request.get(`/analysis/course/${courseId}/distribution`)
}

// 获取雷达图数据
export function getRadarData(courseId) {
  return request.get(`/analysis/course/${courseId}/radar`)
}

// 获取排名数据
export function getRankingData(courseId, limit = 50) {
  return request.get(`/analysis/course/${courseId}/ranking`, { params: { limit } })
}

// 获取目标达成度
export function getAchievementData(courseId) {
  return request.get(`/analysis/course/${courseId}/achievement`)
}

// 获取学生报告
export function getStudentReport(studentId, courseId = null) {
  const params = courseId ? { course_id: courseId } : {}
  return request.get(`/analysis/student/${studentId}/report`, { params })
}

// 获取学生画像
export function getStudentPortrait(studentId, courseId = null) {
  const params = courseId ? { course_id: courseId } : {}
  return request.get(`/analysis/student/${studentId}/portrait`, { params })
}

// 获取成绩预测
export function getPredictions(courseId) {
  return request.post(`/warnings/predict/${courseId}`)
}
