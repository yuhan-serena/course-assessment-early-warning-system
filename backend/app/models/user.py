"""
用户模型
"""
from sqlalchemy import Column, Integer, String, DateTime, Enum, Boolean
from sqlalchemy.orm import relationship
from datetime import datetime
from ..core.database import Base


class User(Base):
    """用户表"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    username = Column(String(50), unique=True, index=True, nullable=False, comment="用户名/学号/工号")
    password_hash = Column(String(255), nullable=False, comment="密码哈希")
    name = Column(String(50), nullable=False, comment="姓名")
    email = Column(String(100), nullable=True, comment="邮箱")
    phone = Column(String(20), nullable=True, comment="手机号")
    grade = Column(String(20), nullable=True, comment="年级，如2022级")
    class_name = Column(String(50), nullable=True, comment="班级")
    role = Column(Enum("teacher", "student", "admin"), default="student", comment="角色")
    avatar = Column(String(255), nullable=True, comment="头像URL")
    is_active = Column(Boolean, default=True, comment="是否激活")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
    
    # 关联关系
    courses_teaching = relationship("Course", back_populates="teacher", foreign_keys="Course.teacher_id")
    course_enrollments = relationship("CourseStudent", back_populates="student")
    grades = relationship("Grade", back_populates="student")
    warning_records = relationship("WarningRecord", back_populates="student")
    messages = relationship("Message", back_populates="user")
    assessment_templates = relationship("AssessmentTemplate", back_populates="teacher")
    attendance_records = relationship("AttendanceRecord", back_populates="student")