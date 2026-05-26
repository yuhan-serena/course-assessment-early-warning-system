"""
消息通知模型
"""
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean, Text, Enum
from sqlalchemy.orm import relationship
from datetime import datetime
from ..core.database import Base


class Message(Base):
    """消息通知表"""
    __tablename__ = "messages"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    title = Column(String(200), nullable=False, comment="消息标题")
    content = Column(Text, nullable=True, comment="消息内容")
    type = Column(Enum("warning", "notice", "system"), default="notice", comment="消息类型")
    is_read = Column(Boolean, default=False, comment="是否已读")
    related_id = Column(Integer, nullable=True, comment="关联ID，如预警记录ID")
    created_at = Column(DateTime, default=datetime.now, comment="创建时间")
    
    # 关联关系
    user = relationship("User", back_populates="messages")
