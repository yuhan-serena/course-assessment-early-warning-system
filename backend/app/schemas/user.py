"""
用户数据验证模型
"""
from pydantic import BaseModel, EmailStr
from typing import Optional
from datetime import datetime


class UserBase(BaseModel):
    """用户基础模型"""
    username: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    grade: Optional[str] = None
    class_name: Optional[str] = None


class UserCreate(UserBase):
    """创建用户"""
    password: str
    role: str = "student"


class UserUpdate(BaseModel):
    """更新用户"""
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    grade: Optional[str] = None
    class_name: Optional[str] = None
    avatar: Optional[str] = None


class UserPasswordUpdate(BaseModel):
    """更新密码"""
    old_password: str
    new_password: str


class UserResponse(UserBase):
    """用户响应"""
    id: int
    role: str
    grade: Optional[str] = None
    class_name: Optional[str] = None
    avatar: Optional[str] = None
    is_active: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    """用户登录"""
    username: str
    password: str


class UserSimple(BaseModel):
    """简化用户信息"""
    id: int
    username: str
    name: str
    
    class Config:
        from_attributes = True
