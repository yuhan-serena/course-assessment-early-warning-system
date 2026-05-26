"""
考勤模型
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Enum, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from ..core.database import Base


class AttendanceSession(Base):
    """考勤会话表（每次签到活动）"""
    __tablename__ = "attendance_sessions"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=False, comment="签到名称，如第1次签到")
    session_time = Column(DateTime, nullable=False, comment="签到时间")
    description = Column(Text, nullable=True, comment="描述")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    
    # 关联关系
    course = relationship("Course", back_populates="attendance_sessions")
    records = relationship("AttendanceRecord", back_populates="session", cascade="all, delete-orphan")


class AttendanceRecord(Base):
    """考勤记录表"""
    __tablename__ = "attendance_records"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    session_id = Column(Integer, ForeignKey("attendance_sessions.id", ondelete="CASCADE"), nullable=False)
    student_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    status = Column(Enum("present", "absent", "late", "leave"), default="absent", comment="出勤状态：出勤/缺勤/迟到/请假")
    remark = Column(String(200), nullable=True, comment="备注")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    
    # 关联关系
    session = relationship("AttendanceSession", back_populates="records")
    student = relationship("User", back_populates="attendance_records")
