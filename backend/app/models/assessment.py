"""
考核项目模型
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Text, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from ..core.database import Base


class AssessmentItem(Base):
    """考核项目表"""
    __tablename__ = "assessment_items"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=False, comment="考核项名称，如平时作业、期末考试")
    weight = Column(Float, nullable=False, comment="权重(0-100)")
    type = Column(String(50), nullable=True, comment="考核类型，如attendance/homework/exam")
    max_score = Column(Float, default=100, comment="满分值")
    target_score = Column(Float, nullable=True, comment="目标分数")
    description = Column(Text, nullable=True, comment="描述")
    order_num = Column(Integer, default=0, comment="排序号")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
    
    # 关联关系
    course = relationship("Course", back_populates="assessment_items")
    grades = relationship("Grade", back_populates="assessment_item", cascade="all, delete-orphan")


class AssessmentTemplate(Base):
    """考核模板表 - 用于继承考核方式"""
    __tablename__ = "assessment_templates"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    teacher_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    name = Column(String(100), nullable=False, comment="模板名称")
    description = Column(Text, nullable=True, comment="模板描述")
    items_config = Column(JSON, nullable=False, comment="考核项配置JSON")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
    
    # 关联关系
    teacher = relationship("User", back_populates="assessment_templates")
