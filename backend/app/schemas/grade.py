"""
成绩数据验证模型
"""
from pydantic import BaseModel, field_validator
from typing import Optional, List, Dict, Any
from datetime import datetime


class GradeBase(BaseModel):
    """成绩基础模型"""
    score: Optional[float] = None
    remark: Optional[str] = None
    
    @field_validator('score')
    @classmethod
    def validate_score(cls, v):
        # 上限由各考核项满分在接口层校验，此处仅禁止负数
        if v is not None and v < 0:
            raise ValueError('成绩不能为负数')
        return v


class GradeCreate(GradeBase):
    """创建成绩"""
    student_id: int
    assessment_item_id: int


class GradeBatchCreate(BaseModel):
    """批量创建成绩"""
    assessment_item_id: int
    grades: List[Dict[str, Any]]  # [{"student_id": 1, "score": 85}, ...]


class GradeUpdate(BaseModel):
    """更新成绩"""
    score: Optional[float] = None
    remark: Optional[str] = None


class GradeResponse(GradeBase):
    """成绩响应"""
    id: int
    student_id: int
    assessment_item_id: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class StudentGradeDetail(BaseModel):
    """学生成绩详情"""
    student_id: int
    student_name: str
    student_username: str
    grades: Dict[str, Any]  # {考核项ID: 成绩}
    total_score: Optional[float] = None
    grade_level: Optional[str] = None
    rank: Optional[int] = None


class GradeConversionRequest(BaseModel):
    """成绩转换请求"""
    score: float
    to_type: str = "level"  # level or percentage


class GradeConversionResponse(BaseModel):
    """成绩转换响应"""
    original_score: float
    converted_value: str
    conversion_type: str
