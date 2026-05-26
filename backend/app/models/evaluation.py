"""
教师评语模型
"""
from sqlalchemy import Column, Integer, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from ..core.database import Base


class StudentEvaluation(Base):
    """教师对学生在某课程内的整体评语（保留历史）"""
    __tablename__ = "student_evaluations"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False, comment="课程ID")
    student_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, comment="学生ID")
    teacher_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="教师ID")
    content = Column(Text, nullable=False, comment="评语内容")
    related_warning_id = Column(
        Integer,
        ForeignKey("warning_records.id", ondelete="SET NULL"),
        nullable=True,
        comment="关联的预警记录ID（如评语由处理预警时产生）"
    )
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")

    course = relationship("Course", foreign_keys=[course_id])
    student = relationship("User", foreign_keys=[student_id])
    teacher = relationship("User", foreign_keys=[teacher_id])
