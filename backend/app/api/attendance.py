"""
考勤管理API
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import Optional
from datetime import datetime

from ..core.database import get_db
from ..core.security import get_current_user, get_current_teacher
from ..models.user import User
from ..models.course import Course, CourseStudent
from ..models.attendance import AttendanceSession, AttendanceRecord
from ..schemas.attendance import (
    AttendanceSessionCreate,
    AttendanceSessionUpdate,
    AttendanceRecordBatchUpdate
)

router = APIRouter(prefix="/attendance", tags=["考勤管理"])


@router.post("/sessions", response_model=dict)
async def create_attendance_session(
    session_data: AttendanceSessionCreate,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """创建考勤会话（添加一次签到）"""
    # 验证课程权限
    course = db.query(Course).filter(
        Course.id == session_data.course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在或无权访问")
    
    # 创建会话
    session = AttendanceSession(
        course_id=session_data.course_id,
        name=session_data.name,
        session_time=session_data.session_time,
        description=session_data.description
    )
    db.add(session)
    db.flush()
    
    # 为所有学生创建默认缺勤记录
    students = db.query(User).join(CourseStudent).filter(
        CourseStudent.course_id == session_data.course_id
    ).all()
    
    for student in students:
        record = AttendanceRecord(
            session_id=session.id,
            student_id=student.id,
            status="absent"
        )
        db.add(record)
    
    db.commit()
    
    return {
        "code": 200,
        "message": "考勤创建成功",
        "data": {
            "id": session.id,
            "name": session.name
        }
    }


@router.get("/sessions/{course_id}", response_model=dict)
async def get_course_attendance_sessions(
    course_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取课程的所有考勤会话"""
    # 验证权限
    if current_user.role == "teacher":
        course = db.query(Course).filter(
            Course.id == course_id,
            Course.teacher_id == current_user.id
        ).first()
    else:
        course = db.query(Course).join(CourseStudent).filter(
            Course.id == course_id,
            CourseStudent.student_id == current_user.id
        ).first()
    
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在或无权访问")
    
    sessions = db.query(AttendanceSession).filter(
        AttendanceSession.course_id == course_id
    ).order_by(AttendanceSession.session_time.desc()).all()
    
    return {
        "code": 200,
        "message": "success",
        "data": [
            {
                "id": s.id,
                "name": s.name,
                "session_time": s.session_time.isoformat(),
                "description": s.description,
                "created_at": s.created_at.isoformat()
            }
            for s in sessions
        ]
    }


@router.delete("/sessions/{session_id}", response_model=dict)
async def delete_attendance_session(
    session_id: int,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """删除考勤会话"""
    session = db.query(AttendanceSession).filter(
        AttendanceSession.id == session_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="考勤会话不存在")
    
    # 验证权限
    course = db.query(Course).filter(
        Course.id == session.course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(status_code=403, detail="无权删除该考勤")
    
    db.delete(session)
    db.commit()
    
    return {
        "code": 200,
        "message": "删除成功",
        "data": None
    }


@router.get("/records/{session_id}", response_model=dict)
async def get_attendance_records(
    session_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取某次考勤的所有记录"""
    session = db.query(AttendanceSession).filter(
        AttendanceSession.id == session_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="考勤会话不存在")
    
    records = db.query(AttendanceRecord).filter(
        AttendanceRecord.session_id == session_id
    ).all()
    
    result = []
    for record in records:
        student = db.query(User).filter(User.id == record.student_id).first()
        result.append({
            "id": record.id,
            "session_id": record.session_id,
            "student_id": record.student_id,
            "student_name": student.name if student else "",
            "student_username": student.username if student else "",
            "status": record.status,
            "remark": record.remark,
            "created_at": record.created_at.isoformat()
        })
    
    return {
        "code": 200,
        "message": "success",
        "data": result
    }


@router.put("/records/{session_id}", response_model=dict)
async def update_attendance_records(
    session_id: int,
    batch_data: AttendanceRecordBatchUpdate,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """批量更新考勤记录"""
    session = db.query(AttendanceSession).filter(
        AttendanceSession.id == session_id
    ).first()
    
    if not session:
        raise HTTPException(status_code=404, detail="考勤会话不存在")
    
    # 验证权限
    course = db.query(Course).filter(
        Course.id == session.course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(status_code=403, detail="无权修改该考勤")
    
    for record_data in batch_data.records:
        record = db.query(AttendanceRecord).filter(
            AttendanceRecord.session_id == session_id,
            AttendanceRecord.student_id == record_data.student_id
        ).first()
        
        if record:
            record.status = record_data.status
            record.remark = record_data.remark
        else:
            # 如果记录不存在，创建新记录
            new_record = AttendanceRecord(
                session_id=session_id,
                student_id=record_data.student_id,
                status=record_data.status,
                remark=record_data.remark
            )
            db.add(new_record)
    
    db.commit()
    
    return {
        "code": 200,
        "message": "更新成功",
        "data": None
    }


@router.get("/stats/{course_id}", response_model=dict)
async def get_attendance_stats(
    course_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取课程考勤统计"""
    # 获取所有考勤会话
    sessions = db.query(AttendanceSession).filter(
        AttendanceSession.course_id == course_id
    ).all()
    
    if not sessions:
        return {
            "code": 200,
            "message": "success",
            "data": {
                "total_sessions": 0,
                "students": []
            }
        }
    
    # 获取所有学生
    students = db.query(User).join(CourseStudent).filter(
        CourseStudent.course_id == course_id
    ).all()
    
    session_ids = [s.id for s in sessions]
    total_sessions = len(sessions)
    
    student_stats = []
    for student in students:
        # 统计该学生的出勤情况
        present_count = db.query(AttendanceRecord).filter(
            AttendanceRecord.session_id.in_(session_ids),
            AttendanceRecord.student_id == student.id,
            AttendanceRecord.status == "present"
        ).count()
        
        late_count = db.query(AttendanceRecord).filter(
            AttendanceRecord.session_id.in_(session_ids),
            AttendanceRecord.student_id == student.id,
            AttendanceRecord.status == "late"
        ).count()
        
        leave_count = db.query(AttendanceRecord).filter(
            AttendanceRecord.session_id.in_(session_ids),
            AttendanceRecord.student_id == student.id,
            AttendanceRecord.status == "leave"
        ).count()
        
        absent_count = total_sessions - present_count - late_count - leave_count
        
        # 出勤率 = (出勤 + 迟到*0.5) / 总次数
        attendance_rate = round(((present_count + late_count * 0.5) / total_sessions) * 100, 1) if total_sessions > 0 else 0
        
        student_stats.append({
            "student_id": student.id,
            "student_name": student.name,
            "student_username": student.username,
            "present_count": present_count,
            "late_count": late_count,
            "leave_count": leave_count,
            "absent_count": absent_count,
            "attendance_rate": attendance_rate
        })
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "total_sessions": total_sessions,
            "students": student_stats
        }
    }


@router.get("/matrix/{course_id}", response_model=dict)
async def get_attendance_matrix(
    course_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取考勤矩阵数据（学生 x 签到次数）"""
    # 获取所有考勤会话
    sessions = db.query(AttendanceSession).filter(
        AttendanceSession.course_id == course_id
    ).order_by(AttendanceSession.session_time).all()
    
    # 获取所有学生
    students = db.query(User).join(CourseStudent).filter(
        CourseStudent.course_id == course_id
    ).all()
    
    # 构建矩阵数据
    matrix = []
    for student in students:
        row = {
            "student_id": student.id,
            "student_name": student.name,
            "student_username": student.username,
            "records": {}
        }
        
        # 计算出勤率
        total = len(sessions)
        present_count = 0
        
        for session in sessions:
            record = db.query(AttendanceRecord).filter(
                AttendanceRecord.session_id == session.id,
                AttendanceRecord.student_id == student.id
            ).first()
            
            status = record.status if record else "absent"
            row["records"][session.id] = status
            
            if status == "present":
                present_count += 1
            elif status == "late":
                present_count += 0.5
        
        row["attendance_rate"] = round((present_count / total) * 100, 1) if total > 0 else 0
        matrix.append(row)
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "sessions": [
                {
                    "id": s.id,
                    "name": s.name,
                    "session_time": s.session_time.isoformat()
                }
                for s in sessions
            ],
            "matrix": matrix
        }
    }
