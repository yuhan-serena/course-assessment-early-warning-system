"""
预警系统API路由
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, List
import numpy as np
from datetime import datetime

from ..core.database import get_db
from ..core.security import get_current_user, get_current_teacher
from ..models.user import User
from ..models.course import Course, CourseStudent
from ..models.assessment import AssessmentItem
from ..models.grade import Grade
from ..models.warning import WarningRule, WarningRecord
from ..models.message import Message
from ..schemas.warning import WarningRuleCreate, WarningRuleUpdate, WarningRecordHandle

router = APIRouter()


@router.post("/rules", response_model=dict)
async def create_warning_rule(
    rule_data: WarningRuleCreate,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """创建预警规则"""
    # 验证课程
    course = db.query(Course).filter(
        Course.id == rule_data.course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在或无权操作")
    
    new_rule = WarningRule(
        course_id=rule_data.course_id,
        name=rule_data.name,
        rule_type=rule_data.rule_type,
        condition=rule_data.condition,
        threshold=rule_data.threshold,
        message=rule_data.message
    )
    
    db.add(new_rule)
    db.commit()
    db.refresh(new_rule)
    
    return {
        "code": 200,
        "message": "预警规则创建成功",
        "data": {
            "id": new_rule.id,
            "name": new_rule.name
        }
    }


@router.get("/rules/course/{course_id}", response_model=dict)
async def get_course_warning_rules(
    course_id: int,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """获取课程预警规则"""
    course = db.query(Course).filter(
        Course.id == course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在或无权访问")
    
    rules = db.query(WarningRule).filter(
        WarningRule.course_id == course_id
    ).all()
    
    return {
        "code": 200,
        "message": "success",
        "data": [
            {
                "id": rule.id,
                "name": rule.name,
                "rule_type": rule.rule_type,
                "condition": rule.condition,
                "threshold": rule.threshold,
                "message": rule.message,
                "is_active": rule.is_active,
                "created_at": rule.created_at.isoformat()
            }
            for rule in rules
        ]
    }


@router.put("/rules/{rule_id}", response_model=dict)
async def update_warning_rule(
    rule_id: int,
    rule_data: WarningRuleUpdate,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """更新预警规则"""
    rule = db.query(WarningRule).filter(WarningRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="规则不存在")
    
    # 验证权限
    course = db.query(Course).filter(
        Course.id == rule.course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(status_code=403, detail="无权修改该规则")
    
    update_data = rule_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(rule, field, value)
    
    db.commit()
    
    return {
        "code": 200,
        "message": "规则更新成功",
        "data": None
    }


@router.delete("/rules/{rule_id}", response_model=dict)
async def delete_warning_rule(
    rule_id: int,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """删除预警规则"""
    rule = db.query(WarningRule).filter(WarningRule.id == rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="规则不存在")
    
    course = db.query(Course).filter(
        Course.id == rule.course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(status_code=403, detail="无权删除该规则")
    
    db.delete(rule)
    db.commit()
    
    return {
        "code": 200,
        "message": "规则删除成功",
        "data": None
    }


@router.post("/check/{course_id}", response_model=dict)
async def check_warnings(
    course_id: int,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """执行预警检测"""
    course = db.query(Course).filter(
        Course.id == course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在或无权操作")
    
    # 获取启用的规则
    rules = db.query(WarningRule).filter(
        WarningRule.course_id == course_id,
        WarningRule.is_active == "active"
    ).all()
    
    # 获取课程学生
    students = db.query(User).join(CourseStudent).filter(
        CourseStudent.course_id == course_id
    ).all()
    
    # 获取考核项目
    items = db.query(AssessmentItem).filter(
        AssessmentItem.course_id == course_id
    ).all()
    
    warnings_created = 0
    
    for rule in rules:
        for student in students:
            triggered = False
            details = {}
            
            if rule.rule_type == "score_below":
                # 单次成绩低于阈值
                threshold = rule.threshold or 60
                item_id = rule.condition.get("assessment_item_id")
                
                if item_id:
                    grade = db.query(Grade).filter(
                        Grade.student_id == student.id,
                        Grade.assessment_item_id == item_id
                    ).first()
                    if grade and grade.score is not None and grade.score < threshold:
                        triggered = True
                        details = {"score": grade.score, "threshold": threshold}
                else:
                    # 检查所有考核项
                    for item in items:
                        grade = db.query(Grade).filter(
                            Grade.student_id == student.id,
                            Grade.assessment_item_id == item.id
                        ).first()
                        if grade and grade.score is not None and grade.score < threshold:
                            triggered = True
                            details = {"item": item.name, "score": grade.score, "threshold": threshold}
                            break
            
            elif rule.rule_type == "total_below":
                # 总评成绩低于阈值
                threshold = rule.threshold or 60
                total = 0
                for item in items:
                    grade = db.query(Grade).filter(
                        Grade.student_id == student.id,
                        Grade.assessment_item_id == item.id
                    ).first()
                    if grade and grade.score is not None:
                        total += grade.score * (item.weight / 100)
                
                if total < threshold:
                    triggered = True
                    details = {"total_score": round(total, 2), "threshold": threshold}
            
            elif rule.rule_type == "consecutive_low":
                # 连续N次低于阈值
                threshold = rule.threshold or 60
                count = rule.condition.get("count", 2)
                
                low_count = 0
                for item in items:
                    grade = db.query(Grade).filter(
                        Grade.student_id == student.id,
                        Grade.assessment_item_id == item.id
                    ).first()
                    if grade and grade.score is not None and grade.score < threshold:
                        low_count += 1
                
                if low_count >= count:
                    triggered = True
                    details = {"low_count": low_count, "threshold": threshold, "required": count}
            
            if triggered:
                # 检查是否已有未处理的预警
                existing = db.query(WarningRecord).filter(
                    WarningRecord.student_id == student.id,
                    WarningRecord.rule_id == rule.id,
                    WarningRecord.status == "pending"
                ).first()
                
                if not existing:
                    # 创建预警记录
                    record = WarningRecord(
                        student_id=student.id,
                        rule_id=rule.id,
                        details=details
                    )
                    db.add(record)
                    db.flush()  # 拿到 record.id 用于消息 related_id
                    
                    # 系统 → 学生：学业预警消息
                    student_msg = Message(
                        user_id=student.id,
                        title=f"学业预警: {rule.name}",
                        content=rule.message or f"您在《{course.name}》课程中触发了预警规则「{rule.name}」",
                        type="warning",
                        related_id=record.id
                    )
                    db.add(student_msg)
                    
                    # 系统 → 教师：学生触发预警提醒（同一条预警双向通知）
                    teacher_msg = Message(
                        user_id=course.teacher_id,
                        title=f"学生 {student.name} 触发预警",
                        content=f"学生 {student.name}（{student.username}）在《{course.name}》触发了预警规则「{rule.name}」，请及时关注。",
                        type="warning",
                        related_id=record.id
                    )
                    db.add(teacher_msg)
                    
                    warnings_created += 1
    
    db.commit()
    
    return {
        "code": 200,
        "message": f"预警检测完成，新增{warnings_created}条预警",
        "data": {
            "new_warnings": warnings_created
        }
    }


@router.get("/records", response_model=dict)
async def get_warning_records(
    course_id: Optional[int] = None,
    status: Optional[str] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取预警记录"""
    query = db.query(WarningRecord).join(WarningRule)
    
    if current_user.role == "teacher":
        # 教师查看自己课程的预警
        teacher_courses = db.query(Course.id).filter(
            Course.teacher_id == current_user.id
        ).subquery()
        query = query.filter(WarningRule.course_id.in_(teacher_courses))
    elif current_user.role == "student":
        # 学生只能看自己的预警
        query = query.filter(WarningRecord.student_id == current_user.id)
    
    if course_id:
        query = query.filter(WarningRule.course_id == course_id)
    
    if status:
        query = query.filter(WarningRecord.status == status)
    
    total = query.count()
    records = query.order_by(WarningRecord.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    result = []
    for record in records:
        student = db.query(User).filter(User.id == record.student_id).first()
        rule = db.query(WarningRule).filter(WarningRule.id == record.rule_id).first()
        course = db.query(Course).filter(Course.id == rule.course_id).first()
        
        # 判断该预警是否已经给学生发出消息（用于前端高亮"未通知"行）
        has_message = db.query(Message).filter(
            Message.user_id == record.student_id,
            Message.related_id == record.id,
            Message.type == "warning"
        ).first() is not None
        
        result.append({
            "id": record.id,
            "student_id": record.student_id,
            "student_name": student.name if student else "",
            "student_username": student.username if student else "",
            "rule_id": record.rule_id,
            "rule_name": rule.name if rule else "",
            "course_id": rule.course_id if rule else None,
            "course_name": course.name if course else "",
            "status": record.status,
            "details": record.details,
            "created_at": record.created_at.isoformat(),
            "handled_at": record.handled_at.isoformat() if record.handled_at else None,
            "handler_note": record.handler_note,
            "has_message": has_message
        })
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "list": result,
            "total": total,
            "page": page,
            "page_size": page_size
        }
    }


@router.post("/records/{record_id}/resend", response_model=dict)
async def resend_warning_message(
    record_id: int,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """对已有预警记录幂等补发消息（学生 + 教师双端）"""
    record = db.query(WarningRecord).filter(WarningRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="预警记录不存在")
    
    rule = db.query(WarningRule).filter(WarningRule.id == record.rule_id).first()
    if not rule:
        raise HTTPException(status_code=404, detail="预警规则不存在")
    course = db.query(Course).filter(
        Course.id == rule.course_id,
        Course.teacher_id == current_user.id
    ).first()
    if not course:
        raise HTTPException(status_code=403, detail="无权操作该预警")
    
    student = db.query(User).filter(User.id == record.student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="学生不存在")
    
    sent = 0
    
    # 给学生补发（如未存在）
    existing_student_msg = db.query(Message).filter(
        Message.user_id == student.id,
        Message.related_id == record.id,
        Message.type == "warning"
    ).first()
    if not existing_student_msg:
        db.add(Message(
            user_id=student.id,
            title=f"学业预警: {rule.name}",
            content=rule.message or f"您在《{course.name}》课程中触发了预警规则「{rule.name}」",
            type="warning",
            related_id=record.id
        ))
        sent += 1
    
    # 给教师补发（如未存在）
    existing_teacher_msg = db.query(Message).filter(
        Message.user_id == course.teacher_id,
        Message.related_id == record.id,
        Message.type == "warning"
    ).first()
    if not existing_teacher_msg:
        db.add(Message(
            user_id=course.teacher_id,
            title=f"学生 {student.name} 触发预警",
            content=f"学生 {student.name}（{student.username}）在《{course.name}》触发了预警规则「{rule.name}」，请及时关注。",
            type="warning",
            related_id=record.id
        ))
        sent += 1
    
    db.commit()
    
    return {
        "code": 200,
        "message": f"补发完成，新增 {sent} 条消息",
        "data": {"sent": sent}
    }


@router.put("/records/{record_id}", response_model=dict)
async def handle_warning_record(
    record_id: int,
    handle_data: WarningRecordHandle,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """处理预警记录"""
    record = db.query(WarningRecord).filter(WarningRecord.id == record_id).first()
    if not record:
        raise HTTPException(status_code=404, detail="预警记录不存在")
    
    rule = db.query(WarningRule).filter(WarningRule.id == record.rule_id).first()
    course = db.query(Course).filter(
        Course.id == rule.course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(status_code=403, detail="无权处理该预警")
    
    record.status = handle_data.status
    record.handler_note = handle_data.handler_note
    record.handled_at = datetime.now()
    
    # 处理完成后，将教师侧该预警相关消息标记已读
    db.query(Message).filter(
        Message.user_id == current_user.id,
        Message.related_id == record.id,
        Message.type == "warning"
    ).update({"is_read": True})
    
    db.commit()
    
    return {
        "code": 200,
        "message": "预警已处理",
        "data": None
    }


@router.post("/predict/{course_id}", response_model=dict)
async def predict_grades(
    course_id: int,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """成绩预测"""
    course = db.query(Course).filter(
        Course.id == course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在或无权访问")
    
    students = db.query(User).join(CourseStudent).filter(
        CourseStudent.course_id == course_id
    ).all()
    
    items = db.query(AssessmentItem).filter(
        AssessmentItem.course_id == course_id
    ).order_by(AssessmentItem.order_num).all()
    
    predictions = []
    
    for student in students:
        scores = []
        total_weight = 0
        current_score = 0
        
        for item in items:
            grade = db.query(Grade).filter(
                Grade.student_id == student.id,
                Grade.assessment_item_id == item.id
            ).first()
            
            if grade and grade.score is not None:
                scores.append(grade.score)
                current_score += grade.score * (item.weight / 100)
                total_weight += item.weight
        
        # 简单线性预测
        if len(scores) >= 2:
            # 使用移动平均
            predicted = np.mean(scores[-3:]) if len(scores) >= 3 else np.mean(scores)
            std = np.std(scores) if len(scores) >= 2 else 10
            
            # 预测总评
            remaining_weight = 100 - total_weight
            predicted_total = current_score + (predicted * remaining_weight / 100)
            
            # 风险评估
            if predicted_total < 60:
                risk_level = "high"
            elif predicted_total < 70:
                risk_level = "medium"
            else:
                risk_level = "low"
            
            predictions.append({
                "student_id": student.id,
                "student_name": student.name,
                "current_score": round(current_score, 2),
                "predicted_score": round(predicted_total, 2),
                "predicted_range": [
                    round(predicted_total - std, 2),
                    round(predicted_total + std, 2)
                ],
                "risk_level": risk_level,
                "details": {
                    "completed_weight": total_weight,
                    "average_score": round(np.mean(scores), 2)
                }
            })
    
    # 按风险等级排序
    risk_order = {"high": 0, "medium": 1, "low": 2}
    predictions.sort(key=lambda x: (risk_order[x["risk_level"]], x["predicted_score"]))
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "predictions": predictions,
            "high_risk_count": len([p for p in predictions if p["risk_level"] == "high"]),
            "medium_risk_count": len([p for p in predictions if p["risk_level"] == "medium"])
        }
    }
