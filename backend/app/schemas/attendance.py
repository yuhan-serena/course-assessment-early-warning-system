"""
考勤数据验证模型
"""
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class AttendanceSessionCreate(BaseModel):
    """创建考勤会话"""
    course_id: int
    name: str
    session_time: datetime
    description: Optional[str] = None


class AttendanceSessionUpdate(BaseModel):
    """更新考勤会话"""
    name: Optional[str] = None
    session_time: Optional[datetime] = None
    description: Optional[str] = None


class AttendanceSessionResponse(BaseModel):
    """考勤会话响应"""
    id: int
    course_id: int
    name: str
    session_time: datetime
    description: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True


class AttendanceRecordCreate(BaseModel):
    """创建/更新考勤记录"""
    student_id: int
    status: str  # present, absent, late, leave
    remark: Optional[str] = None


class AttendanceRecordBatchUpdate(BaseModel):
    """批量更新考勤记录"""
    records: List[AttendanceRecordCreate]


class AttendanceRecordResponse(BaseModel):
    """考勤记录响应"""
    id: int
    session_id: int
    student_id: int
    student_name: Optional[str] = None
    student_username: Optional[str] = None
    status: str
    remark: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
