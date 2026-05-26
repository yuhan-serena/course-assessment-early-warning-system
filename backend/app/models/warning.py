"""
预警模型
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Float, Text, Enum, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from ..core.database import Base


class WarningRule(Base):
    """预警规则表"""
    __tablename__ = "warning_rules"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    course_id = Column(Integer, ForeignKey("courses.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(100), nullable=False, comment="规则名称")
    rule_type = Column(String(50), nullable=False, comment="规则类型: score_below/consecutive_low/absence")
    condition = Column(JSON, nullable=False, comment="规则条件JSON")
    threshold = Column(Float, nullable=True, comment="阈值")
    message = Column(Text, nullable=True, comment="预警消息模板")
    is_active = Column(Enum("active", "inactive"), default="active", comment="是否启用")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    updated_at = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment="更新时间")
    
    # 关联关系
    course = relationship("Course", back_populates="warning_rules")
    records = relationship("WarningRecord", back_populates="rule", cascade="all, delete-orphan")


class WarningRecord(Base):
    """预警记录表"""
    __tablename__ = "warning_records"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    student_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    rule_id = Column(Integer, ForeignKey("warning_rules.id", ondelete="CASCADE"), nullable=False)
    status = Column(Enum("pending", "handled", "ignored"), default="pending", comment="处理状态")
    details = Column(JSON, nullable=True, comment="详情JSON")
    handled_at = Column(DateTime, nullable=True, comment="处理时间")
    handler_note = Column(Text, nullable=True, comment="处理备注")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    
    # 关联关系
    student = relationship("User", back_populates="warning_records")
    rule = relationship("WarningRule", back_populates="records")
