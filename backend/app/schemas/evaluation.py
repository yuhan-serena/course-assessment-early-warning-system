"""教师评语 Schema"""
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, Field


class EvaluationCreate(BaseModel):
    course_id: int
    student_id: int
    content: str = Field(..., min_length=1, max_length=2000)
    related_warning_id: Optional[int] = None
    notify_student: bool = True  # 是否同步给学生发一条消息（默认 True）


class EvaluationResponse(BaseModel):
    id: int
    course_id: int
    course_name: Optional[str] = None
    student_id: int
    student_name: Optional[str] = None
    teacher_id: int
    teacher_name: Optional[str] = None
    content: str
    related_warning_id: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
