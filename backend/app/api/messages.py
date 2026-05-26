from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session
from sqlalchemy import desc
from datetime import datetime
from ..core.database import get_db
from ..core.security import get_current_user, get_current_teacher
from ..models.user import User
from ..models.message import Message
from ..models.course import Course, CourseStudent
from ..schemas.message import MessageResponse, MessageUpdate, MessageCreate

router = APIRouter()


class PublishNoticeRequest(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    scope: str = Field(..., description="course | all_my_students")
    course_id: Optional[int] = None

@router.get("/", response_model=dict)
async def get_messages(
    skip: int = 0,
    limit: int = 50,
    is_read: Optional[bool] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取当前用户的消息列表"""
    query = db.query(Message).filter(Message.user_id == current_user.id)
    
    if is_read is not None:
        query = query.filter(Message.is_read == is_read)
    
    total = query.count()
    messages = query.order_by(Message.created_at.desc()).offset(skip).limit(limit).all()
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "total": total,
            "list": [MessageResponse.model_validate(msg) for msg in messages]
        }
    }

@router.put("/{message_id}/read", response_model=dict)
async def mark_message_read(
    message_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """标记消息为已读"""
    message = db.query(Message).filter(
        Message.id == message_id,
        Message.user_id == current_user.id
    ).first()
    
    if not message:
        raise HTTPException(status_code=404, detail="消息不存在")
    
    message.is_read = True
    db.commit()
    
    return {
        "code": 200,
        "message": "success"
    }

@router.put("/read-all", response_model=dict)
async def mark_all_read(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """一键已读"""
    db.query(Message).filter(
        Message.user_id == current_user.id,
        Message.is_read == False
    ).update({"is_read": True})
    
    db.commit()
    
    return {
        "code": 200,
        "message": "全部已读成功"
    }

@router.get("/unread-count", response_model=dict)
async def get_unread_count(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取未读消息数量"""
    count = db.query(Message).filter(
        Message.user_id == current_user.id,
        Message.is_read == False
    ).count()
    
    return {
        "code": 200,
        "data": {
            "count": count
        }
    }


@router.post("/publish", response_model=dict)
async def publish_notice(
    payload: PublishNoticeRequest,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    """教师发布通知，按课程或自己所有学生范围批量发送
    - scope=course 时 course_id 必填，且该课程必须属于当前教师
    - scope=all_my_students 时，给当前教师名下所有课程的学生（去重）发送
    """
    scope = payload.scope or "course"
    
    # 解析收件人
    recipient_ids: list[int] = []
    
    if scope == "course":
        if not payload.course_id:
            raise HTTPException(status_code=400, detail="范围为课程时 course_id 必填")
        course = db.query(Course).filter(
            Course.id == payload.course_id,
            Course.teacher_id == current_user.id,
        ).first()
        if not course:
            raise HTTPException(status_code=404, detail="课程不存在或无权操作")
        rows = db.query(CourseStudent.student_id).filter(
            CourseStudent.course_id == payload.course_id
        ).all()
        recipient_ids = [r[0] for r in rows]
    elif scope == "all_my_students":
        course_ids = [c.id for c in db.query(Course).filter(Course.teacher_id == current_user.id).all()]
        if course_ids:
            rows = db.query(CourseStudent.student_id).filter(
                CourseStudent.course_id.in_(course_ids)
            ).distinct().all()
            recipient_ids = [r[0] for r in rows]
    else:
        raise HTTPException(status_code=400, detail="未知的发送范围")
    
    if not recipient_ids:
        return {"code": 200, "message": "无可发送收件人", "data": {"sent": 0}}
    
    # 同一批共享 created_at，便于后续按 (teacher_id, title, created_at) 聚合
    now = datetime.now()
    title = payload.title.strip()
    content = payload.content.strip()
    
    for uid in recipient_ids:
        db.add(Message(
            user_id=uid,
            title=title,
            content=content,
            type="notice",
            related_id=current_user.id,  # 借用 related_id 记录发布人，方便聚合识别
            created_at=now,
        ))
    
    db.commit()
    
    return {
        "code": 200,
        "message": f"通知已发送给 {len(recipient_ids)} 名学生",
        "data": {"sent": len(recipient_ids), "published_at": now.isoformat()},
    }


@router.get("/published", response_model=dict)
async def list_published_notices(
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    """教师端：聚合查看自己发布过的通知
    聚合维度：(title, type=notice, created_at, related_id=teacher_id)
    """
    # 取出该教师发布过的 notice（用 related_id=teacher_id 作为发布人标识）
    msgs = db.query(Message).filter(
        Message.related_id == current_user.id,
        Message.type == "notice",
    ).order_by(desc(Message.created_at)).limit(2000).all()
    
    # 聚合：相同 title + 同一秒级 created_at 视为同一批
    buckets: dict[tuple, dict] = {}
    for m in msgs:
        key = (m.title, m.created_at.replace(microsecond=0).isoformat() if m.created_at else None)
        if key not in buckets:
            buckets[key] = {
                "title": m.title,
                "content": m.content,
                "created_at": m.created_at.isoformat() if m.created_at else None,
                "recipient_count": 0,
                "read_count": 0,
            }
        buckets[key]["recipient_count"] += 1
        if m.is_read:
            buckets[key]["read_count"] += 1
    
    result = sorted(buckets.values(), key=lambda x: x["created_at"] or "", reverse=True)
    
    return {
        "code": 200,
        "message": "success",
        "data": {"list": result, "total": len(result)},
    }
