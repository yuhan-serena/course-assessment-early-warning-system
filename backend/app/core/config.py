"""
应用配置模块
"""
from pydantic_settings import BaseSettings
from typing import Optional
import os


class Settings(BaseSettings):
    """应用配置"""
    # 数据库配置
    DATABASE_URL: str = "mysql+pymysql://root:newpassword@localhost:3306/course_assessment"
    
    # JWT配置
    SECRET_KEY: str = "your-super-secret-key-change-in-production-2025"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 1440  # 24小时
    
    # 应用配置
    DEBUG: bool = True
    API_PREFIX: str = "/api"
    
    # CORS配置
    CORS_ORIGINS: list = ["http://localhost:5173", "http://localhost:5174", "http://localhost:3000", "http://127.0.0.1:5173", "http://127.0.0.1:5174"]
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()
