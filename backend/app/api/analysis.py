"""
学情分析API路由
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, List
import numpy as np
from collections import defaultdict

from ..core.database import get_db
from ..core.security import get_current_user, get_current_teacher
from ..models.user import User
from ..models.course import Course, CourseStudent
from ..models.assessment import AssessmentItem
from ..models.grade import Grade

router = APIRouter()

# 考核类型中英文映射
TYPE_NAME_MAP = {
    "homework": "作业",
    "exam": "考试",
    "attendance": "出勤",
    "project": "项目",
    "lab": "实验",
    "quiz": "测验",
    "presentation": "演讲",
    "other": "其他"
}


@router.get("/course/{course_id}/distribution", response_model=dict)
async def get_grade_distribution(
    course_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取课程成绩分布数据（用于柱状图）"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在")
    
    # 获取所有学生的总评成绩
    students = db.query(User).join(CourseStudent).filter(
        CourseStudent.course_id == course_id
    ).all()
    
    items = db.query(AssessmentItem).filter(
        AssessmentItem.course_id == course_id
    ).all()
    
    total_scores = []
    for student in students:
        total = 0
        for item in items:
            grade = db.query(Grade).filter(
                Grade.student_id == student.id,
                Grade.assessment_item_id == item.id
            ).first()
            if grade and grade.score is not None:
                total += grade.score * (item.weight / 100)
        total_scores.append(total)
    
    # 统计分布（10分一段，用于折线图）
    distribution_detail = {
        "0-10": 0,
        "10-20": 0,
        "20-30": 0,
        "30-40": 0,
        "40-50": 0,
        "50-60": 0,
        "60-70": 0,
        "70-80": 0,
        "80-90": 0,
        "90-100": 0
    }
    
    # 五等级分布（用于饼图）
    distribution = {
        "优秀(90-100)": 0,
        "良好(80-89)": 0,
        "中等(70-79)": 0,
        "及格(60-69)": 0,
        "不及格(0-59)": 0
    }
    
    for score in total_scores:
        # 10分一段统计
        if score >= 90:
            distribution_detail["90-100"] += 1
            distribution["优秀(90-100)"] += 1
        elif score >= 80:
            distribution_detail["80-90"] += 1
            distribution["良好(80-89)"] += 1
        elif score >= 70:
            distribution_detail["70-80"] += 1
            distribution["中等(70-79)"] += 1
        elif score >= 60:
            distribution_detail["60-70"] += 1
            distribution["及格(60-69)"] += 1
        elif score >= 50:
            distribution_detail["50-60"] += 1
            distribution["不及格(0-59)"] += 1
        elif score >= 40:
            distribution_detail["40-50"] += 1
            distribution["不及格(0-59)"] += 1
        elif score >= 30:
            distribution_detail["30-40"] += 1
            distribution["不及格(0-59)"] += 1
        elif score >= 20:
            distribution_detail["20-30"] += 1
            distribution["不及格(0-59)"] += 1
        elif score >= 10:
            distribution_detail["10-20"] += 1
            distribution["不及格(0-59)"] += 1
        else:
            distribution_detail["0-10"] += 1
            distribution["不及格(0-59)"] += 1
    
    # 计算统计数据
    if total_scores:
        stats = {
            "average": round(np.mean(total_scores), 2),
            "max": round(max(total_scores), 2),
            "min": round(min(total_scores), 2),
            "median": round(np.median(total_scores), 2),
            "std": round(np.std(total_scores), 2),
            "pass_rate": round(len([s for s in total_scores if s >= 60]) / len(total_scores) * 100, 2)
        }
    else:
        stats = {"average": 0, "max": 0, "min": 0, "median": 0, "std": 0, "pass_rate": 0}
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "distribution": distribution,
            "distribution_detail": distribution_detail,
            "stats": stats,
            "total_students": len(students)
        }
    }


@router.get("/course/{course_id}/radar", response_model=dict)
async def get_assessment_radar(
    course_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取各考核项平均分雷达图数据"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在")
    
    items = db.query(AssessmentItem).filter(
        AssessmentItem.course_id == course_id
    ).order_by(AssessmentItem.order_num).all()
    
    radar_data = []
    for item in items:
        # 计算该考核项的平均分
        avg_score = db.query(func.avg(Grade.score)).filter(
            Grade.assessment_item_id == item.id,
            Grade.score.isnot(None)
        ).scalar() or 0
        
        # 计算得分率
        score_rate = round((avg_score / item.max_score) * 100, 2) if item.max_score > 0 else 0
        
        radar_data.append({
            "name": item.name,
            "average": round(avg_score, 2),
            "max_score": item.max_score,
            "score_rate": score_rate,
            "weight": item.weight
        })
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "items": radar_data
        }
    }


@router.get("/course/{course_id}/ranking", response_model=dict)
async def get_course_ranking(
    course_id: int,
    limit: int = 50,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取课程成绩排名"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在")
    
    students = db.query(User).join(CourseStudent).filter(
        CourseStudent.course_id == course_id
    ).all()
    
    items = db.query(AssessmentItem).filter(
        AssessmentItem.course_id == course_id
    ).all()
    
    # 计算每个学生的总评
    student_scores = []
    for student in students:
        total = 0
        for item in items:
            grade = db.query(Grade).filter(
                Grade.student_id == student.id,
                Grade.assessment_item_id == item.id
            ).first()
            if grade and grade.score is not None:
                total += grade.score * (item.weight / 100)
        
        student_scores.append({
            "student_id": student.id,
            "student_name": student.name,
            "student_username": student.username,
            "total_score": round(total, 2)
        })
    
    # 排序
    student_scores.sort(key=lambda x: x["total_score"], reverse=True)
    
    # 添加排名
    for idx, item in enumerate(student_scores[:limit], 1):
        item["rank"] = idx
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "ranking": student_scores[:limit],
            "total_students": len(students)
        }
    }


@router.get("/course/{course_id}/achievement", response_model=dict)
async def get_achievement_analysis(
    course_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取目标达成度分析"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在")
    
    items = db.query(AssessmentItem).filter(
        AssessmentItem.course_id == course_id
    ).all()
    
    achievement_data = []
    for item in items:
        if item.target_score is None:
            continue
        
        # 计算实际平均分
        avg_score = db.query(func.avg(Grade.score)).filter(
            Grade.assessment_item_id == item.id,
            Grade.score.isnot(None)
        ).scalar() or 0
        
        # 计算达成度
        achievement_rate = round((avg_score / item.target_score) * 100, 2) if item.target_score > 0 else 0
        
        achievement_data.append({
            "item_name": item.name,
            "target_score": item.target_score,
            "actual_average": round(avg_score, 2),
            "achievement_rate": achievement_rate,
            "status": "达成" if achievement_rate >= 100 else "未达成"
        })
    
    # 计算整体达成度
    if achievement_data:
        overall_rate = round(np.mean([a["achievement_rate"] for a in achievement_data]), 2)
    else:
        overall_rate = 0
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "items": achievement_data,
            "overall_achievement_rate": overall_rate
        }
    }


@router.get("/student/{student_id}/report", response_model=dict)
async def get_student_report(
    student_id: int,
    course_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取学生个人学情报告"""
    # 权限检查
    if current_user.role == "student" and current_user.id != student_id:
        raise HTTPException(status_code=403, detail="只能查看自己的报告")
    
    student = db.query(User).filter(User.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="学生不存在")
    
    # 获取学生选修的课程
    if course_id:
        courses = db.query(Course).join(CourseStudent).filter(
            CourseStudent.student_id == student_id,
            Course.id == course_id
        ).all()
    else:
        courses = db.query(Course).join(CourseStudent).filter(
            CourseStudent.student_id == student_id
        ).all()
    
    course_reports = []
    for course in courses:
        items = db.query(AssessmentItem).filter(
            AssessmentItem.course_id == course.id
        ).order_by(AssessmentItem.order_num).all()
        
        # 获取学生成绩和班级平均分
        item_data = []
        student_total = 0
        class_total = 0
        
        for item in items:
            # 学生分数
            grade = db.query(Grade).filter(
                Grade.student_id == student_id,
                Grade.assessment_item_id == item.id
            ).first()
            student_score = grade.score if grade and grade.score else 0
            
            # 班级平均分
            class_avg = db.query(func.avg(Grade.score)).filter(
                Grade.assessment_item_id == item.id,
                Grade.score.isnot(None)
            ).scalar() or 0
            
            target_score = item.target_score
            gap_to_target = None
            if target_score is not None:
                gap_to_target = round(student_score - target_score, 2)
            item_data.append({
                "name": item.name,
                "weight": item.weight,
                "max_score": item.max_score,
                "student_score": round(student_score, 2),
                "class_average": round(class_avg, 2),
                "difference": round(student_score - class_avg, 2),
                "target_score": target_score,
                "gap_to_target": gap_to_target
            })
            
            student_total += student_score * (item.weight / 100)
            class_total += class_avg * (item.weight / 100)
        
        # 计算排名
        all_students = db.query(User).join(CourseStudent).filter(
            CourseStudent.course_id == course.id
        ).all()
        
        scores_list = []
        for s in all_students:
            total = 0
            for item in items:
                g = db.query(Grade).filter(
                    Grade.student_id == s.id,
                    Grade.assessment_item_id == item.id
                ).first()
                if g and g.score:
                    total += g.score * (item.weight / 100)
            scores_list.append((s.id, total))
        
        scores_list.sort(key=lambda x: x[1], reverse=True)
        rank = next((i + 1 for i, (sid, _) in enumerate(scores_list) if sid == student_id), 0)
        
        course_reports.append({
            "course_id": course.id,
            "course_name": course.name,
            "items": item_data,
            "student_total": round(student_total, 2),
            "class_average": round(class_total, 2),
            "rank": rank,
            "total_students": len(all_students)
        })
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "student": {
                "id": student.id,
                "name": student.name,
                "username": student.username
            },
            "courses": course_reports
        }
    }


@router.get("/student/{student_id}/portrait", response_model=dict)
async def get_student_portrait(
    student_id: int,
    course_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取学生学习画像数据（含班级平均对比）"""
    if current_user.role == "student" and current_user.id != student_id:
        raise HTTPException(status_code=403, detail="只能查看自己的画像")
    
    student = db.query(User).filter(User.id == student_id).first()
    if not student:
        raise HTTPException(status_code=404, detail="学生不存在")
    
    # 获取学生所有课程（或指定课程）
    if course_id:
        courses = db.query(Course).filter(Course.id == course_id).all()
    else:
        courses = db.query(Course).join(CourseStudent).filter(
            CourseStudent.student_id == student_id
        ).all()
    
    # 按类型汇总成绩
    type_scores = defaultdict(list)
    type_class_scores = defaultdict(list)  # 班级平均
    
    for course in courses:
        items = db.query(AssessmentItem).filter(
            AssessmentItem.course_id == course.id
        ).all()
        
        # 获取该课程所有学生
        course_students = db.query(User).join(CourseStudent).filter(
            CourseStudent.course_id == course.id
        ).all()
        
        for item in items:
            # 学生个人成绩
            grade = db.query(Grade).filter(
                Grade.student_id == student_id,
                Grade.assessment_item_id == item.id
            ).first()
            
            if grade and grade.score:
                item_type = item.type or "其他"
                type_scores[item_type].append(grade.score)
            
            # 班级所有学生成绩（用于计算平均）
            item_type = item.type or "其他"
            for cs in course_students:
                cs_grade = db.query(Grade).filter(
                    Grade.student_id == cs.id,
                    Grade.assessment_item_id == item.id
                ).first()
                if cs_grade and cs_grade.score:
                    type_class_scores[item_type].append(cs_grade.score)
    
    # 计算各维度平均分（个人和班级）
    dimensions = []
    for type_name in set(list(type_scores.keys()) + list(type_class_scores.keys())):
        student_avg = round(np.mean(type_scores[type_name]), 2) if type_scores[type_name] else 0
        class_avg = round(np.mean(type_class_scores[type_name]), 2) if type_class_scores[type_name] else 0
        # 将英文类型转换为中文显示
        chinese_name = TYPE_NAME_MAP.get(type_name, type_name)
        dimensions.append({
            "dimension": chinese_name,
            "score": student_avg,
            "class_average": class_avg
        })
    
    # 计算学习投入度（简化版本）
    total_grades = db.query(Grade).filter(Grade.student_id == student_id).count()
    graded_count = db.query(Grade).filter(
        Grade.student_id == student_id,
        Grade.score.isnot(None)
    ).count()
    
    engagement_score = round((graded_count / total_grades * 100) if total_grades > 0 else 0, 2)
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "student": {
                "id": student.id,
                "name": student.name
            },
            "dimensions": dimensions,
            "engagement": {
                "score": engagement_score,
                "level": "高" if engagement_score >= 80 else "中" if engagement_score >= 60 else "低"
            },
            "course_count": len(courses)
        }
    }
