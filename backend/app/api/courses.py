"""
课程管理API路由
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, List

from ..core.database import get_db
from ..core.security import get_current_user, get_current_teacher
from ..models.user import User
from ..models.course import Course, CourseStudent
from ..models.assessment import AssessmentItem
from ..schemas.course import CourseCreate, CourseUpdate, CourseResponse

router = APIRouter()


@router.get("", response_model=dict)
async def get_courses(
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    keyword: Optional[str] = None,
    semester: Optional[str] = None,
    is_archived: Optional[bool] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取课程列表"""
    query = db.query(Course)
    
    # 教师只能看自己的课程，学生看已选的课程
    if current_user.role == "teacher":
        query = query.filter(Course.teacher_id == current_user.id)
    elif current_user.role == "student":
        # 获取学生已选课程ID
        enrolled_course_ids = db.query(CourseStudent.course_id).filter(
            CourseStudent.student_id == current_user.id
        ).subquery()
        query = query.filter(Course.id.in_(enrolled_course_ids))
    
    # 关键词搜索
    if keyword:
        query = query.filter(
            (Course.name.like(f"%{keyword}%")) | 
            (Course.code.like(f"%{keyword}%"))
        )
    
    # 学期筛选
    if semester:
        query = query.filter(Course.semester == semester)
    
    # 归档状态筛选
    if is_archived is not None:
        query = query.filter(Course.is_archived == is_archived)
    
    # 总数
    total = query.count()
    
    # 分页
    courses = query.order_by(Course.created_at.desc()).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    # 构建响应数据
    course_list = []
    for course in courses:
        student_count = db.query(func.count(CourseStudent.id)).filter(
            CourseStudent.course_id == course.id
        ).scalar()
        
        teacher = db.query(User).filter(User.id == course.teacher_id).first()
        
        course_list.append({
            "id": course.id,
            "name": course.name,
            "code": course.code,
            "semester": course.semester,
            "description": course.description,
            "credits": course.credits,
            "teacher_id": course.teacher_id,
            "teacher_name": teacher.name if teacher else None,
            "is_archived": course.is_archived,
            "student_count": student_count,
            "created_at": course.created_at.isoformat()
        })
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "list": course_list,
            "total": total,
            "page": page,
            "page_size": page_size
        }
    }


@router.post("", response_model=dict)
async def create_course(
    course_data: CourseCreate,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """创建课程"""
    new_course = Course(
        name=course_data.name,
        code=course_data.code,
        semester=course_data.semester,
        description=course_data.description,
        credits=course_data.credits,
        teacher_id=current_user.id
    )
    
    db.add(new_course)
    db.commit()
    db.refresh(new_course)
    
    return {
        "code": 200,
        "message": "课程创建成功",
        "data": {
            "id": new_course.id,
            "name": new_course.name,
            "code": new_course.code
        }
    }


@router.get("/{course_id}", response_model=dict)
async def get_course_detail(
    course_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取课程详情"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在"
        )
    
    # 权限检查
    if current_user.role == "teacher" and course.teacher_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问该课程"
        )
    
    if current_user.role == "student":
        enrollment = db.query(CourseStudent).filter(
            CourseStudent.course_id == course_id,
            CourseStudent.student_id == current_user.id
        ).first()
        if not enrollment:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="您未选修该课程"
            )
    
    # 获取学生数量
    student_count = db.query(func.count(CourseStudent.id)).filter(
        CourseStudent.course_id == course_id
    ).scalar()
    
    # 获取考核项目
    assessment_items = db.query(AssessmentItem).filter(
        AssessmentItem.course_id == course_id
    ).order_by(AssessmentItem.order_num).all()
    
    teacher = db.query(User).filter(User.id == course.teacher_id).first()
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "id": course.id,
            "name": course.name,
            "code": course.code,
            "semester": course.semester,
            "description": course.description,
            "credits": course.credits,
            "teacher_id": course.teacher_id,
            "teacher_name": teacher.name if teacher else None,
            "is_archived": course.is_archived,
            "student_count": student_count,
            "created_at": course.created_at.isoformat(),
            "assessment_items": [
                {
                    "id": item.id,
                    "name": item.name,
                    "weight": item.weight,
                    "type": item.type,
                    "max_score": item.max_score,
                    "target_score": item.target_score,
                    "order_num": item.order_num
                }
                for item in assessment_items
            ]
        }
    }


@router.put("/{course_id}", response_model=dict)
async def update_course(
    course_id: int,
    course_data: CourseUpdate,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """更新课程"""
    course = db.query(Course).filter(
        Course.id == course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在或无权修改"
        )
    
    # 更新字段
    update_data = course_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(course, field, value)
    
    db.commit()
    db.refresh(course)
    
    return {
        "code": 200,
        "message": "课程更新成功",
        "data": {
            "id": course.id,
            "name": course.name
        }
    }


@router.delete("/{course_id}", response_model=dict)
async def delete_course(
    course_id: int,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """删除课程"""
    course = db.query(Course).filter(
        Course.id == course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在或无权删除"
        )
    
    db.delete(course)
    db.commit()
    
    return {
        "code": 200,
        "message": "课程删除成功",
        "data": None
    }


@router.get("/{course_id}/students", response_model=dict)
async def get_course_students(
    course_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=200),
    keyword: Optional[str] = None,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """获取课程学生列表"""
    course = db.query(Course).filter(
        Course.id == course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在或无权访问"
        )
    
    # 查询学生
    query = db.query(User).join(CourseStudent).filter(
        CourseStudent.course_id == course_id
    )
    
    if keyword:
        query = query.filter(
            (User.username.like(f"%{keyword}%")) |
            (User.name.like(f"%{keyword}%"))
        )
    
    total = query.count()
    students = query.offset((page - 1) * page_size).limit(page_size).all()
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "list": [
                {
                    "id": s.id,
                    "username": s.username,
                    "name": s.name,
                    "email": s.email,
                    "phone": s.phone,
                    "grade": s.grade,
                    "class_name": s.class_name
                }
                for s in students
            ],
            "total": total,
            "page": page,
            "page_size": page_size
        }
    }
