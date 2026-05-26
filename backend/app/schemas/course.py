"""
课程数据验证模型
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from .user import UserSimple


class CourseBase(BaseModel):
    """课程基础模型"""
    name: str
    code: Optional[str] = None
    semester: Optional[str] = None
    description: Optional[str] = None
    credits: Optional[int] = 0


class CourseCreate(CourseBase):
    """创建课程"""
    pass


class CourseUpdate(BaseModel):
    """更新课程"""
    name: Optional[str] = None
    code: Optional[str] = None
    semester: Optional[str] = None
    description: Optional[str] = None
    credits: Optional[int] = None
    is_archived: Optional[bool] = None


class CourseResponse(CourseBase):
    """课程响应"""
    id: int
    teacher_id: int
    is_archived: bool
    created_at: datetime
    student_count: Optional[int] = 0
    teacher_name: Optional[str] = None
    
    class Config:
        from_attributes = True


class CourseDetail(CourseResponse):
    """课程详情"""
    teacher: Optional[UserSimple] = None
    assessment_items: Optional[List] = []


class CourseStudentAdd(BaseModel):
    """添加学生到课程"""
    student_ids: List[int]


class CourseStudentImport(BaseModel):
    """导入学生信息"""
    username: str
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
