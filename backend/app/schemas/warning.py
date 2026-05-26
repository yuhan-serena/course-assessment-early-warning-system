"""
预警数据验证模型
"""
from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


class WarningRuleBase(BaseModel):
    """预警规则基础模型"""
    name: str
    rule_type: str  # score_below, consecutive_low, absence, prediction
    condition: Dict[str, Any]
    threshold: Optional[float] = None
    message: Optional[str] = None


class WarningRuleCreate(WarningRuleBase):
    """创建预警规则"""
    course_id: int


class WarningRuleUpdate(BaseModel):
    """更新预警规则"""
    name: Optional[str] = None
    rule_type: Optional[str] = None
    condition: Optional[Dict[str, Any]] = None
    threshold: Optional[float] = None
    message: Optional[str] = None
    is_active: Optional[str] = None


class WarningRuleResponse(WarningRuleBase):
    """预警规则响应"""
    id: int
    course_id: int
    is_active: str
    created_at: datetime
    
    class Config:
        from_attributes = True


class WarningRecordResponse(BaseModel):
    """预警记录响应"""
    id: int
    student_id: int
    student_name: str
    student_username: str
    rule_id: int
    rule_name: str
    status: str
    details: Optional[Dict[str, Any]] = None
    created_at: datetime
    handled_at: Optional[datetime] = None
    handler_note: Optional[str] = None
    
    class Config:
        from_attributes = True


class WarningRecordHandle(BaseModel):
    """处理预警记录"""
    status: str  # handled, ignored
    handler_note: Optional[str] = None


class PredictionResult(BaseModel):
    """成绩预测结果"""
    student_id: int
    student_name: str
    current_score: float
    predicted_score: float
    predicted_range: List[float]  # [min, max]
    risk_level: str  # low, medium, high
    details: Optional[Dict[str, Any]] = None
