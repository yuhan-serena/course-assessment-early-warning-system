"""
考核项目数据验证模型
"""
from pydantic import BaseModel, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime


class AssessmentItemBase(BaseModel):
    """考核项目基础模型"""
    name: str
    weight: float
    type: Optional[str] = None
    max_score: float = 100
    target_score: Optional[float] = None
    description: Optional[str] = None
    order_num: Optional[int] = 0
    
    @field_validator('weight')
    @classmethod
    def validate_weight(cls, v):
        if v < 0 or v > 100:
            raise ValueError('权重必须在0-100之间')
        return v


class AssessmentItemCreate(AssessmentItemBase):
    """创建考核项目"""
    course_id: int


class AssessmentItemBatchCreate(BaseModel):
    """批量创建考核项目"""
    course_id: int
    items: List[AssessmentItemBase]


class AssessmentItemUpdate(BaseModel):
    """更新考核项目"""
    name: Optional[str] = None
    weight: Optional[float] = None
    type: Optional[str] = None
    max_score: Optional[float] = None
    target_score: Optional[float] = None
    description: Optional[str] = None
    order_num: Optional[int] = None


class AssessmentItemResponse(AssessmentItemBase):
    """考核项目响应"""
    id: int
    course_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class AssessmentTemplateBase(BaseModel):
    """考核模板基础模型"""
    name: str
    description: Optional[str] = None
    items_config: List[Dict[str, Any]]


class AssessmentTemplateCreate(AssessmentTemplateBase):
    """创建考核模板"""
    pass


class AssessmentTemplateResponse(AssessmentTemplateBase):
    """考核模板响应"""
    id: int
    teacher_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class ApplyTemplateRequest(BaseModel):
    """应用模板请求"""
    template_id: int
    course_id: int
