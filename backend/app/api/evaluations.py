"""
教师评语 API
"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import Optional

from ..core.database import get_db
from ..core.security import get_current_user, get_current_teacher
from ..models.user import User
from ..models.course import Course, CourseStudent
from ..models.evaluation import StudentEvaluation
from ..models.message import Message
from ..schemas.evaluation import EvaluationCreate

router = APIRouter()


def _serialize(eva: StudentEvaluation, db: Session) -> dict:
    course = db.query(Course).filter(Course.id == eva.course_id).first()
    student = db.query(User).filter(User.id == eva.student_id).first()
    teacher = db.query(User).filter(User.id == eva.teacher_id).first()
    return {
        "id": eva.id,
        "course_id": eva.course_id,
        "course_name": course.name if course else None,
        "student_id": eva.student_id,
        "student_name": student.name if student else None,
        "student_username": student.username if student else None,
        "teacher_id": eva.teacher_id,
        "teacher_name": teacher.name if teacher else None,
        "content": eva.content,
        "related_warning_id": eva.related_warning_id,
        "created_at": eva.created_at.isoformat() if eva.created_at else None,
        "updated_at": eva.updated_at.isoformat() if eva.updated_at else None,
    }


@router.post("", response_model=dict)
async def create_evaluation(
    data: EvaluationCreate,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    """教师对学生在某课程内写评语（允许多条历史，最新一条作为当前评语）"""
    # 校验课程归属
    course = db.query(Course).filter(
        Course.id == data.course_id,
        Course.teacher_id == current_user.id,
    ).first()
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在或无权操作")
    
    # 校验学生确实选课
    enrolled = db.query(CourseStudent).filter(
        CourseStudent.course_id == data.course_id,
        CourseStudent.student_id == data.student_id,
    ).first()
    if not enrolled:
        raise HTTPException(status_code=400, detail="该学生未选修本课程")
    
    eva = StudentEvaluation(
        course_id=data.course_id,
        student_id=data.student_id,
        teacher_id=current_user.id,
        content=data.content,
        related_warning_id=data.related_warning_id,
    )
    db.add(eva)
    db.flush()
    
    # 自动给学生发一条 notice 消息
    if data.notify_student:
        msg = Message(
            user_id=data.student_id,
            title=f"老师对你在《{course.name}》中的评语",
            content=data.content,
            type="notice",
            related_id=eva.id,
        )
        db.add(msg)
    
    db.commit()
    db.refresh(eva)
    
    return {
        "code": 200,
        "message": "评语已发布",
        "data": _serialize(eva, db),
    }


@router.get("/course/{course_id}/student/{student_id}", response_model=dict)
async def get_course_student_evaluations(
    course_id: int,
    student_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取某课程内某学生的全部评语，倒序，列表第一条为最新评语"""
    # 学生只能查自己；教师只能查自己课程内的
    if current_user.role == "student" and current_user.id != student_id:
        raise HTTPException(status_code=403, detail="只能查看自己的评语")
    if current_user.role == "teacher":
        course = db.query(Course).filter(
            Course.id == course_id,
            Course.teacher_id == current_user.id,
        ).first()
        if not course:
            raise HTTPException(status_code=403, detail="无权查看该课程评语")
    
    items = db.query(StudentEvaluation).filter(
        StudentEvaluation.course_id == course_id,
        StudentEvaluation.student_id == student_id,
    ).order_by(StudentEvaluation.created_at.desc()).all()
    
    result = [_serialize(it, db) for it in items]
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "list": result,
            "latest": result[0] if result else None,
            "total": len(result),
        },
    }


@router.get("/student/{student_id}", response_model=dict)
async def get_student_all_evaluations(
    student_id: int,
    course_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """获取学生收到的全部评语（学生主视图），可按 course_id 过滤；
    每门课只返回最新一条"""
    if current_user.role == "student" and current_user.id != student_id:
        raise HTTPException(status_code=403, detail="只能查看自己的评语")
    
    query = db.query(StudentEvaluation).filter(StudentEvaluation.student_id == student_id)
    if course_id:
        query = query.filter(StudentEvaluation.course_id == course_id)
    items = query.order_by(StudentEvaluation.created_at.desc()).all()
    
    # 每门课只保留最新一条
    seen_courses = set()
    latest_per_course = []
    for it in items:
        if it.course_id in seen_courses:
            continue
        seen_courses.add(it.course_id)
        latest_per_course.append(_serialize(it, db))
    
    return {
        "code": 200,
        "message": "success",
        "data": {"list": latest_per_course},
    }


@router.delete("/{evaluation_id}", response_model=dict)
async def delete_evaluation(
    evaluation_id: int,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    """删除评语（只能删自己写的）"""
    eva = db.query(StudentEvaluation).filter(StudentEvaluation.id == evaluation_id).first()
    if not eva:
        raise HTTPException(status_code=404, detail="评语不存在")
    if eva.teacher_id != current_user.id:
        raise HTTPException(status_code=403, detail="只能删除自己写的评语")
    db.delete(eva)
    db.commit()
    return {"code": 200, "message": "评语已删除", "data": None}
