import request from './request'

// 添加学生到课程
export function addStudentsToCourse(courseId, studentIds) {
  return request.post(`/students/course/${courseId}/add`, { student_ids: studentIds })
}

// 从课程移除学生
export function removeStudentFromCourse(courseId, studentId) {
  return request.delete(`/students/course/${courseId}/student/${studentId}`)
}

// 导入学生Excel
export function importStudents(courseId, file) {
  const formData = new FormData()
  formData.append('file', file)
  return request.post(`/students/course/${courseId}/import`, formData, {
    headers: { 'Content-Type': 'multipart/form-data' }
  })
}

// 下载导入模板
export function downloadTemplate() {
  return request.get('/students/template/download', {
    responseType: 'blob'
  })
}

// 搜索学生
export function searchStudents(keyword) {
  return request.get('/students/search', { params: { keyword } })
}
