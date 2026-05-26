"""
学生管理API路由
"""
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from typing import List
import pandas as pd
from io import BytesIO

from ..core.database import get_db
from ..core.security import get_current_teacher, get_password_hash
from ..models.user import User
from ..models.course import Course, CourseStudent
from ..schemas.course import CourseStudentAdd, CourseStudentImport

router = APIRouter()


@router.post("/course/{course_id}/add", response_model=dict)
async def add_students_to_course(
    course_id: int,
    student_data: CourseStudentAdd,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """手动添加学生到课程"""
    # 验证课程
    course = db.query(Course).filter(
        Course.id == course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在或无权操作"
        )
    
    added_count = 0
    skipped_count = 0
    
    for student_id in student_data.student_ids:
        # 检查学生是否存在
        student = db.query(User).filter(
            User.id == student_id,
            User.role == "student"
        ).first()
        
        if not student:
            skipped_count += 1
            continue
        
        # 检查是否已经在课程中
        existing = db.query(CourseStudent).filter(
            CourseStudent.course_id == course_id,
            CourseStudent.student_id == student_id
        ).first()
        
        if existing:
            skipped_count += 1
            continue
        
        # 添加到课程
        course_student = CourseStudent(
            course_id=course_id,
            student_id=student_id
        )
        db.add(course_student)
        added_count += 1
    
    db.commit()
    
    return {
        "code": 200,
        "message": f"成功添加{added_count}名学生，跳过{skipped_count}名",
        "data": {
            "added": added_count,
            "skipped": skipped_count
        }
    }


@router.post("/course/{course_id}/import", response_model=dict)
async def import_students_from_excel(
    course_id: int,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """从Excel导入学生到课程"""
    # 验证课程
    course = db.query(Course).filter(
        Course.id == course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在或无权操作"
        )
    
    # 读取Excel文件
    try:
        contents = await file.read()
        df = pd.read_excel(BytesIO(contents))
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Excel文件读取失败: {str(e)}"
        )
    
    # 验证必要列
    required_columns = ['学号', '姓名']
    for col in required_columns:
        if col not in df.columns:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Excel文件缺少必要列: {col}"
            )
    
    added_count = 0
    created_count = 0
    skipped_count = 0
    errors = []
    
    for idx, row in df.iterrows():
        try:
            username = str(row['学号']).strip()
            name = str(row['姓名']).strip()
            email = str(row.get('邮箱', '')).strip() if pd.notna(row.get('邮箱')) else None
            phone = str(row.get('手机号', '')).strip() if pd.notna(row.get('手机号')) else None
            
            if not username or not name:
                skipped_count += 1
                continue
            
            # 查找或创建学生
            student = db.query(User).filter(User.username == username).first()
            
            if not student:
                # 创建新学生账号，默认密码为学号
                student = User(
                    username=username,
                    password_hash=get_password_hash(username),
                    name=name,
                    email=email,
                    phone=phone,
                    role="student"
                )
                db.add(student)
                db.flush()
                created_count += 1
            
            # 检查是否已在课程中
            existing = db.query(CourseStudent).filter(
                CourseStudent.course_id == course_id,
                CourseStudent.student_id == student.id
            ).first()
            
            if existing:
                skipped_count += 1
                continue
            
            # 添加到课程
            course_student = CourseStudent(
                course_id=course_id,
                student_id=student.id
            )
            db.add(course_student)
            added_count += 1
            
        except Exception as e:
            errors.append(f"第{idx + 2}行处理失败: {str(e)}")
    
    db.commit()
    
    return {
        "code": 200,
        "message": f"导入完成: 新增{created_count}个账号，添加{added_count}名学生到课程",
        "data": {
            "created": created_count,
            "added": added_count,
            "skipped": skipped_count,
            "errors": errors[:10] if errors else []
        }
    }


@router.delete("/course/{course_id}/student/{student_id}", response_model=dict)
async def remove_student_from_course(
    course_id: int,
    student_id: int,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """从课程中移除学生"""
    # 验证课程
    course = db.query(Course).filter(
        Course.id == course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在或无权操作"
        )
    
    # 删除关联
    result = db.query(CourseStudent).filter(
        CourseStudent.course_id == course_id,
        CourseStudent.student_id == student_id
    ).delete()
    
    if result == 0:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="该学生不在课程中"
        )
    
    db.commit()
    
    return {
        "code": 200,
        "message": "学生已从课程中移除",
        "data": None
    }


@router.get("/template/download")
async def download_student_template():
    """下载学生导入模板"""
    from fastapi.responses import StreamingResponse
    
    # 创建模板DataFrame
    template_df = pd.DataFrame({
        '学号': ['202501001', '202501002'],
        '姓名': ['张三', '李四'],
        '邮箱': ['zhangsan@example.com', 'lisi@example.com'],
        '手机号': ['13800138001', '13800138002']
    })
    
    # 写入Excel
    output = BytesIO()
    template_df.to_excel(output, index=False, engine='openpyxl')
    output.seek(0)
    
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": "attachment; filename=student_import_template.xlsx"
        }
    )


@router.get("/search", response_model=dict)
async def search_students(
    keyword: str,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """搜索学生（用于添加到课程）"""
    students = db.query(User).filter(
        User.role == "student",
        (User.username.like(f"%{keyword}%")) | (User.name.like(f"%{keyword}%"))
    ).limit(20).all()
    
    return {
        "code": 200,
        "message": "success",
        "data": [
            {
                "id": s.id,
                "username": s.username,
                "name": s.name,
                "email": s.email
            }
            for s in students
        ]
    }
