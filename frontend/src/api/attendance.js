import request from './request'

// 创建考勤会话
export function createAttendanceSession(data) {
  return request.post('/attendance/sessions', data)
}

// 获取课程考勤会话列表
export function getAttendanceSessions(courseId) {
  return request.get(`/attendance/sessions/${courseId}`)
}

// 删除考勤会话
export function deleteAttendanceSession(sessionId) {
  return request.delete(`/attendance/sessions/${sessionId}`)
}

// 获取考勤记录
export function getAttendanceRecords(sessionId) {
  return request.get(`/attendance/records/${sessionId}`)
}

// 批量更新考勤记录
export function updateAttendanceRecords(sessionId, records) {
  return request.put(`/attendance/records/${sessionId}`, { records })
}

// 获取考勤统计
export function getAttendanceStats(courseId) {
  return request.get(`/attendance/stats/${courseId}`)
}

// 获取考勤矩阵
export function getAttendanceMatrix(courseId) {
  return request.get(`/attendance/matrix/${courseId}`)
}
