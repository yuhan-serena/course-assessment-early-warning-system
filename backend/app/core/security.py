"""
安全认证模块 - JWT Token 处理
"""
from datetime import datetime, timedelta
from typing import Optional, Union
from jose import JWTError, jwt
from passlib.context import CryptContext
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from .config import settings
from .database import get_db

# 密码加密上下文
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# OAuth2 密码Bearer
oauth2_scheme = OAuth2PasswordBearer(tokenUrl=f"{settings.API_PREFIX}/auth/login")


def verify_password(plain_password: str, hashed_password: str) -> bool:
    """验证密码"""
    return pwd_context.verify(plain_password, hashed_password)


def get_password_hash(password: str) -> str:
    """生成密码哈希"""
    return pwd_context.hash(password)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    """创建访问令牌"""
    to_encode = data.copy()
    # JWT 规范要求 sub 为字符串，这里统一转换避免解码时报错
    if "sub" in to_encode:
        to_encode["sub"] = str(to_encode["sub"])
    if expires_delta:
        expire = datetime.utcnow() + expires_delta
    else:
        expire = datetime.utcnow() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    return encoded_jwt


def decode_token(token: str) -> Optional[dict]:
    """解码令牌"""
    try:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
        return payload
    except JWTError:
        return None


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db)
):
    """获取当前用户"""
    from ..models.user import User
    
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="无法验证凭据",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    print(f"[DEBUG] Received token: {token[:50]}..." if token and len(token) > 50 else f"[DEBUG] Received token: {token}")
    
    payload = decode_token(token)
    print(f"[DEBUG] Decoded payload: {payload}")
    
    if payload is None:
        print("[DEBUG] Token decode failed!")
        raise credentials_exception
    
    user_id = payload.get("sub")
    print(f"[DEBUG] User ID from token: {user_id}, type: {type(user_id)}")
    
    if user_id is None:
        print("[DEBUG] No user_id in payload!")
        raise credentials_exception

    # token 中 sub 是字符串，查询时需要转为 int
    try:
        user_id_int = int(user_id)
    except (TypeError, ValueError):
        print(f"[DEBUG] Invalid user_id type: {user_id}")
        raise credentials_exception
    
    user = db.query(User).filter(User.id == user_id_int).first()
    if user is None:
        print(f"[DEBUG] User not found for id: {user_id}")
        raise credentials_exception
    
    print(f"[DEBUG] Found user: {user.username}")
    return user


async def get_current_teacher(current_user = Depends(get_current_user)):
    """获取当前教师用户"""
    if current_user.role != "teacher":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要教师权限"
        )
    return current_user


async def get_current_student(current_user = Depends(get_current_user)):
    """获取当前学生用户"""
    if current_user.role != "student":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要学生权限"
        )
    return current_user
