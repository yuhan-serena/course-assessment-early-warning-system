import request from './request'

// 登录
export function login(username, password) {
  return request.post('/auth/login', { username, password })
}

// 注册
export function register(data) {
  return request.post('/auth/register', data)
}

// 获取当前用户信息
export function getUserInfo() {
  return request.get('/auth/me')
}

// 登出
export function logout() {
  return request.post('/auth/logout')
}

// 修改密码
export function changePassword(oldPassword, newPassword) {
  return request.put('/auth/password', {
    old_password: oldPassword,
    new_password: newPassword
  })
}

// 更新个人信息
export function updateProfile(data) {
  return request.put('/auth/profile', data)
}
