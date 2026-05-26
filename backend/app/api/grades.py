"""
成绩管理API路由
"""
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, List, Dict
import pandas as pd
from io import BytesIO
from fastapi.responses import StreamingResponse
from urllib.parse import quote

from ..core.database import get_db
from ..core.security import get_current_user, get_current_teacher
from ..models.user import User
from ..models.course import Course, CourseStudent
from ..models.assessment import AssessmentItem
from ..models.grade import Grade
from ..schemas.grade import GradeCreate, GradeUpdate, GradeBatchCreate

router = APIRouter()

# 等级转换规则（百分制 0–100）
GRADE_MAPPING = {
    'A': (90, 100),
    'B': (80, 89),
    'C': (70, 79),
    'D': (60, 69),
    'F': (0, 59)
}


def score_to_grade_percent(pct: float) -> str:
    """按百分制（0–100）分档"""
    if pct is None:
        return "-"
    try:
        p = float(pct)
    except (TypeError, ValueError):
        return "-"
    if p >= 90:
        return "A"
    if p >= 80:
        return "B"
    if p >= 70:
        return "C"
    if p >= 60:
        return "D"
    return "F"


def score_to_grade(score: float, max_score: Optional[float] = None) -> str:
    """分数转等级。
    若提供 max_score 且大于 0：先按 score/max_score 换算为百分制再分档；
    否则将 score 视为已是百分制（如总评按同一标尺归一后、或历史数据）。
    """
    if score is None:
        return "-"
    try:
        s = float(score)
    except (TypeError, ValueError):
        return "-"
    if max_score is not None and max_score > 0:
        pct = s / float(max_score) * 100
    else:
        pct = s
    return score_to_grade_percent(pct)


def grade_to_score_range(grade: str) -> tuple:
    """等级转分数范围"""
    return GRADE_MAPPING.get(grade.upper(), (0, 0))


def _max_score_cap(item: AssessmentItem) -> float:
    """考核项满分上限，用于校验原始分"""
    m = item.max_score
    if m is not None and m > 0:
        return float(m)
    return 100.0


def _assert_raw_score_range(score: Optional[float], item: AssessmentItem) -> None:
    """原始分须在 [0, 该项满分] 内，不再静默截断"""
    if score is None:
        return
    cap = _max_score_cap(item)
    if score < 0 or score > cap:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"成绩必须在 0～{cap} 之间",
        )


def _max_total_weighted(items: List[AssessmentItem]) -> float:
    """课程加权总评理论满分"""
    return sum(_max_score_cap(it) * (float(it.weight) / 100.0) for it in items)


@router.post("/batch", response_model=dict)
async def batch_create_grades(
    grade_data: GradeBatchCreate,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """批量录入成绩"""
    # 验证考核项目
    item = db.query(AssessmentItem).filter(
        AssessmentItem.id == grade_data.assessment_item_id
    ).first()
    
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="考核项目不存在"
        )
    
    # 验证课程权限
    course = db.query(Course).filter(
        Course.id == item.course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权操作该课程"
        )
    
    updated_count = 0
    created_count = 0
    
    for grade_item in grade_data.grades:
        student_id = grade_item.get("student_id")
        score = grade_item.get("score")
        remark = grade_item.get("remark", "")
        
        # 检查学生是否在课程中
        enrollment = db.query(CourseStudent).filter(
            CourseStudent.course_id == item.course_id,
            CourseStudent.student_id == student_id
        ).first()
        
        if not enrollment:
            continue

        if score is not None:
            _assert_raw_score_range(score, item)
        
        # 查找已有成绩
        existing_grade = db.query(Grade).filter(
            Grade.student_id == student_id,
            Grade.assessment_item_id == grade_data.assessment_item_id
        ).first()
        
        if existing_grade:
            existing_grade.score = score
            existing_grade.remark = remark
            updated_count += 1
        else:
            new_grade = Grade(
                student_id=student_id,
                assessment_item_id=grade_data.assessment_item_id,
                score=score,
                remark=remark
            )
            db.add(new_grade)
            created_count += 1
    
    db.commit()
    
    return {
        "code": 200,
        "message": f"成绩录入成功: 新增{created_count}条，更新{updated_count}条",
        "data": {
            "created": created_count,
            "updated": updated_count
        }
    }


@router.put("/{grade_id}", response_model=dict)
async def update_grade(
    grade_id: int,
    grade_data: GradeUpdate,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """更新单个成绩"""
    grade = db.query(Grade).filter(Grade.id == grade_id).first()
    
    if not grade:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="成绩记录不存在"
        )
    
    # 验证权限
    item = db.query(AssessmentItem).filter(
        AssessmentItem.id == grade.assessment_item_id
    ).first()
    if not item:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="考核项目不存在"
        )
    course = db.query(Course).filter(
        Course.id == item.course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权修改该成绩"
        )
    
    if grade_data.score is not None:
        _assert_raw_score_range(grade_data.score, item)
        grade.score = grade_data.score
    if grade_data.remark is not None:
        grade.remark = grade_data.remark
    
    db.commit()
    
    return {
        "code": 200,
        "message": "成绩更新成功",
        "data": {
            "id": grade.id,
            "score": grade.score
        }
    }


@router.get("/course/{course_id}", response_model=dict)
async def get_course_grades(
    course_id: int,
    assessment_item_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取课程所有成绩（教师用）"""
    course = db.query(Course).filter(Course.id == course_id).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在"
        )
    
    # 获取课程学生
    students = db.query(User).join(CourseStudent).filter(
        CourseStudent.course_id == course_id
    ).all()
    
    # 获取考核项目
    items = db.query(AssessmentItem).filter(
        AssessmentItem.course_id == course_id
    ).order_by(AssessmentItem.order_num).all()

    max_total = _max_total_weighted(items)
    
    # 构建成绩数据
    student_grades = []
    for student in students:
        grades_dict = {}
        total_score = 0
        total_weight = 0
        
        for item in items:
            grade = db.query(Grade).filter(
                Grade.student_id == student.id,
                Grade.assessment_item_id == item.id
            ).first()
            
            score = grade.score if grade and grade.score is not None else None
            grades_dict[str(item.id)] = {
                "score": score,
                "grade_id": grade.id if grade else None
            }
            
            if score is not None:
                total_score += score * (item.weight / 100)
                total_weight += item.weight
        
        # 计算总评
        final_score = round(total_score, 2) if total_weight > 0 else None
        
        if final_score is None:
            gl = "-"
        elif max_total > 0:
            gl = score_to_grade(final_score, max_total)
        else:
            gl = score_to_grade(final_score)
        
        student_grades.append({
            "student_id": student.id,
            "student_name": student.name,
            "student_username": student.username,
            "grades": grades_dict,
            "total_score": final_score,
            "grade_level": gl
        })
    
    # 计算排名
    valid_scores = [(i, s["total_score"]) for i, s in enumerate(student_grades) if s["total_score"] is not None]
    valid_scores.sort(key=lambda x: x[1], reverse=True)
    
    for rank, (idx, _) in enumerate(valid_scores, 1):
        student_grades[idx]["rank"] = rank
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "assessment_items": [
                {"id": item.id, "name": item.name, "weight": item.weight, "max_score": item.max_score}
                for item in items
            ],
            "students": student_grades
        }
    }


@router.get("/student/{student_id}/course/{course_id}", response_model=dict)
async def get_student_course_grades(
    student_id: int,
    course_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取学生某课程成绩"""
    # 权限检查
    if current_user.role == "student" and current_user.id != student_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="只能查看自己的成绩"
        )
    
    # 验证选课
    enrollment = db.query(CourseStudent).filter(
        CourseStudent.course_id == course_id,
        CourseStudent.student_id == student_id
    ).first()
    
    if not enrollment:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="未选修该课程"
        )
    
    # 获取考核项目和成绩
    items = db.query(AssessmentItem).filter(
        AssessmentItem.course_id == course_id
    ).order_by(AssessmentItem.order_num).all()

    max_total = _max_total_weighted(items)
    
    grades_list = []
    total_score = 0
    
    for item in items:
        grade = db.query(Grade).filter(
            Grade.student_id == student_id,
            Grade.assessment_item_id == item.id
        ).first()
        
        score = grade.score if grade else None
        grades_list.append({
            "item_id": item.id,
            "item_name": item.name,
            "weight": item.weight,
            "max_score": item.max_score,
            "score": score,
            "weighted_score": round(score * item.weight / 100, 2) if score else None,
            "grade_level": score_to_grade(score, item.max_score) if score is not None else "-"
        })
        
        if score is not None:
            total_score += score * (item.weight / 100)
    
    ts = round(total_score, 2)
    if max_total > 0:
        total_gl = score_to_grade(ts, max_total)
    else:
        total_gl = score_to_grade(ts)
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "grades": grades_list,
            "total_score": ts,
            "grade_level": total_gl
        }
    }


@router.get("/export/{course_id}")
async def export_course_grades(
    course_id: int,
    class_name: Optional[str] = Query(None, description="按班级过滤"),
    warning_status: str = Query("any", description="any | warning | safe"),
    include_evaluation: bool = Query(True, description="是否包含教师评语列"),
    include_remark: bool = Query(False, description="是否包含成绩备注"),
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """导出课程成绩为Excel（支持班级/预警状态筛选，含课程名/班级/学期/排名/预警/评语等字段）"""
    from datetime import datetime as _dt
    from ..models.warning import WarningRecord, WarningRule
    from ..models.evaluation import StudentEvaluation
    
    course = db.query(Course).filter(
        Course.id == course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在或无权访问"
        )
    
    # 学生列表（含班级过滤）
    student_q = db.query(User).join(CourseStudent).filter(
        CourseStudent.course_id == course_id
    )
    if class_name:
        student_q = student_q.filter(User.class_name == class_name)
    students = student_q.all()
    
    items = db.query(AssessmentItem).filter(
        AssessmentItem.course_id == course_id
    ).order_by(AssessmentItem.order_num).all()

    max_total = _max_total_weighted(items)
    
    # 预计算所有学生总评，用于全班排名（基于全部学生，不是过滤后的）
    all_students = db.query(User).join(CourseStudent).filter(
        CourseStudent.course_id == course_id
    ).all()
    rank_map: dict = {}
    score_pairs = []
    for s in all_students:
        ts_all = 0.0
        any_score = False
        for it in items:
            g = db.query(Grade).filter(
                Grade.student_id == s.id,
                Grade.assessment_item_id == it.id
            ).first()
            if g and g.score is not None:
                ts_all += g.score * (it.weight / 100)
                any_score = True
        if any_score:
            score_pairs.append((s.id, round(ts_all, 2)))
    score_pairs.sort(key=lambda x: x[1], reverse=True)
    for idx, (sid, _v) in enumerate(score_pairs, 1):
        rank_map[sid] = idx
    
    # 预查预警状态 & 评语
    # 预警：基于本课程的规则
    course_rules = db.query(WarningRule.id).filter(WarningRule.course_id == course_id).subquery()
    
    data = []
    for student in students:
        row = {
            "课程名称": course.name,
            "学期": course.semester or "",
            "班级": student.class_name or "",
            "学号": student.username,
            "姓名": student.name,
        }
        
        total_score = 0
        has_any = False
        for item in items:
            grade = db.query(Grade).filter(
                Grade.student_id == student.id,
                Grade.assessment_item_id == item.id
            ).first()
            
            score = grade.score if grade else None
            row[f"{item.name}({item.weight}%)"] = score
            if include_remark:
                row[f"{item.name}-备注"] = grade.remark if grade and grade.remark else ""
            
            if score is not None:
                total_score += score * (item.weight / 100)
                has_any = True
        
        ts = round(total_score, 2)
        row["总评成绩"] = ts
        row["等级"] = score_to_grade(ts, max_total) if max_total > 0 else score_to_grade(ts)
        row["班级排名"] = rank_map.get(student.id, "")
        
        # 预警状态
        wq = db.query(WarningRecord).filter(
            WarningRecord.student_id == student.id,
            WarningRecord.rule_id.in_(course_rules),
        )
        pending = wq.filter(WarningRecord.status == "pending").first()
        handled = wq.filter(WarningRecord.status == "handled").first()
        if pending:
            w_status = "pending"
        elif handled:
            w_status = "handled"
        else:
            w_status = "none"
        row["预警状态"] = {"pending": "待处理", "handled": "已处理", "none": "正常"}[w_status]
        
        # 评语
        if include_evaluation:
            eva = db.query(StudentEvaluation).filter(
                StudentEvaluation.course_id == course_id,
                StudentEvaluation.student_id == student.id,
            ).order_by(StudentEvaluation.created_at.desc()).first()
            row["教师评语"] = eva.content if eva else ""
        
        # 按 warning_status 过滤
        if warning_status == "warning" and w_status == "none":
            continue
        if warning_status == "safe" and w_status != "none":
            continue
        
        data.append(row)
    
    df = pd.DataFrame(data)
    output = BytesIO()
    df.to_excel(output, index=False, engine='openpyxl')
    output.seek(0)
    
    # 文件名加日期戳
    ts_tag = _dt.now().strftime("%Y%m%d")
    cls_tag = f"_{class_name}" if class_name else ""
    encoded_filename = quote(f"{course.name}{cls_tag}_成绩单_{ts_tag}.xlsx")
    
    return StreamingResponse(
        output,
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{encoded_filename}"
        }
    )


@router.get("/course/{course_id}/class-names", response_model=dict)
async def list_course_class_names(
    course_id: int,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db),
):
    """获取课程内学生的班级名集合，用于导出筛选下拉"""
    course = db.query(Course).filter(
        Course.id == course_id,
        Course.teacher_id == current_user.id,
    ).first()
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在或无权访问")
    
    rows = db.query(User.class_name).join(CourseStudent).filter(
        CourseStudent.course_id == course_id,
        User.class_name.isnot(None),
    ).distinct().all()
    classes = sorted({r[0] for r in rows if r[0]})
    return {
        "code": 200,
        "message": "success",
        "data": {"list": classes},
    }


@router.post("/convert", response_model=dict)
async def convert_grade(
    score: float,
    to_type: str = "level"
):
    """成绩转换"""
    if to_type == "level":
        result = score_to_grade(score)
    else:
        result = str(score)
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "original": score,
            "converted": result,
            "type": to_type
        }
    }
