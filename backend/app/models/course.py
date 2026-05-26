"""
课程模型
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from ..core.database import Base


class Course(Base):
    """课程表"""
    __tablename__ = "courses"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment="课程名称")
    code = Column(String(50), nullable=True, comment="课程代码")
    teacher_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="教师ID")
    semester = Column(String(50), nullable=True, comment="学期，如2025-2025-1")
    description = Column(Text, nullable=True, comment="课程描述")
    credits = Column(Integer, default=0, comment="学分")
    is_archived = Column(Boolean, default=False, comment="是否归档")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
    
    # 关联关系
    teacher = relationship("User", back_populates="courses_teaching", foreign_keys=[teacher_id])
    students = relationship("CourseStudent", back_populates="course", cascade="all, delete-orphan")
    assessment_items = relationship("AssessmentItem", back_populates="course", cascade="all, delete-orphan")
    warning_rules = relationship("WarningRule", back_populates="course", cascade="all, delete-orphan")
    attendance_sessions = relationship("AttendanceSession", back_populates="course", cascade="all, delete-orphan")


class CourseStudent(Base):
    """课程-学生关联表"""
    __tablename__ = "course_students"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    student_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    enrolled_at = Column(DateTime, default=datetime.now, comment="加入时间")
    
    # 关联关系
    course = relationship("Course", back_populates="students")
    student = relationship("User", back_populates="course_enrollments")
