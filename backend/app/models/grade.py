"""
成绩模型
"""
from sqlalchemy import Column, Integer, DateTime, ForeignKey, Float, Text
from sqlalchemy.orm import relationship
from datetime import datetime
from ..core.database import Base


class Grade(Base):
    """成绩表"""
    __tablename__ = "grades"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    assessment_item_id = Column(Integer, ForeignKey("assessment_items.id", ondelete="CASCADE"), nullable=False)
    score = Column(Float, nullable=True, comment="成绩分数")
    remark = Column(Text, nullable=True, comment="备注")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
    
    # 关联关系
    student = relationship("User", back_populates="grades")
    assessment_item = relationship("AssessmentItem", back_populates="grades")
