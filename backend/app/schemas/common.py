"""
通用响应模型
"""
from pydantic import BaseModel
from typing import Any, Optional, List


class ResponseBase(BaseModel):
    """基础响应模型"""
    code: int = 200
    message: str = "success"
    data: Optional[Any] = None


class PageInfo(BaseModel):
    """分页信息"""
    total: int
    page: int
    page_size: int
    total_pages: int


class PageResponse(ResponseBase):
    """分页响应"""
    page_info: Optional[PageInfo] = None


class Token(BaseModel):
    """Token响应"""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Token数据"""
    user_id: Optional[int] = None
    username: Optional[str] = None
    role: Optional[str] = None
