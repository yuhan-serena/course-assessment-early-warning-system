"""
考核项目API路由
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..core.database import get_db
from ..core.security import get_current_user, get_current_teacher
from ..models.user import User
from ..models.course import Course
from ..models.assessment import AssessmentItem
from ..schemas.assessment import (
    AssessmentItemCreate, 
    AssessmentItemUpdate, 
    AssessmentItemBatchCreate
)

router = APIRouter()


@router.get("/course/{course_id}", response_model=dict)
async def get_course_assessments(
    course_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取课程考核项目列表"""
    course = db.query(Course).filter(Course.id == course_id).first()
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在"
        )
    
    items = db.query(AssessmentItem).filter(
        AssessmentItem.course_id == course_id
    ).order_by(AssessmentItem.order_num).all()
    
    # 计算总权重
    total_weight = sum(item.weight for item in items)
    
    return {
        "code": 200,
        "message": "success",
        "data": {
            "list": [
                {
                    "id": item.id,
                    "course_id": item.course_id,
                    "name": item.name,
                    "weight": item.weight,
                    "type": item.type,
                    "max_score": item.max_score,
                    "target_score": item.target_score,
                    "description": item.description,
                    "order_num": item.order_num,
                    "created_at": item.created_at.isoformat()
                }
                for item in items
            ],
            "total_weight": total_weight
        }
    }


@router.post("", response_model=dict)
async def create_assessment_item(
    item_data: AssessmentItemCreate,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """创建考核项目"""
    # 验证课程
    course = db.query(Course).filter(
        Course.id == item_data.course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在或无权操作"
        )
    
    # 检查权重总和
    existing_weight = db.query(func.sum(AssessmentItem.weight)).filter(
        AssessmentItem.course_id == item_data.course_id
    ).scalar() or 0
    
    if existing_weight + item_data.weight > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"权重总和不能超过100%，当前已有{existing_weight}%"
        )
    
    # 获取排序号
    max_order = db.query(func.max(AssessmentItem.order_num)).filter(
        AssessmentItem.course_id == item_data.course_id
    ).scalar() or 0
    
    new_item = AssessmentItem(
        course_id=item_data.course_id,
        name=item_data.name,
        weight=item_data.weight,
        type=item_data.type,
        max_score=item_data.max_score,
        target_score=item_data.target_score,
        description=item_data.description,
        order_num=max_order + 1
    )
    
    db.add(new_item)
    db.commit()
    db.refresh(new_item)
    
    return {
        "code": 200,
        "message": "考核项目创建成功",
        "data": {
            "id": new_item.id,
            "name": new_item.name,
            "weight": new_item.weight
        }
    }


from sqlalchemy import func


@router.post("/batch", response_model=dict)
async def batch_create_assessment_items(
    batch_data: AssessmentItemBatchCreate,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """批量创建考核项目"""
    # 验证课程
    course = db.query(Course).filter(
        Course.id == batch_data.course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="课程不存在或无权操作"
        )
    
    # 检查权重总和
    total_weight = sum(item.weight for item in batch_data.items)
    if total_weight > 100:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"权重总和({total_weight}%)超过100%"
        )
    
    # 删除原有考核项目
    db.query(AssessmentItem).filter(
        AssessmentItem.course_id == batch_data.course_id
    ).delete()
    
    # 批量创建
    created_items = []
    for idx, item_data in enumerate(batch_data.items):
        new_item = AssessmentItem(
            course_id=batch_data.course_id,
            name=item_data.name,
            weight=item_data.weight,
            type=item_data.type,
            max_score=item_data.max_score,
            target_score=item_data.target_score,
            description=item_data.description,
            order_num=idx + 1
        )
        db.add(new_item)
        created_items.append(new_item)
    
    db.commit()
    
    return {
        "code": 200,
        "message": f"成功创建{len(created_items)}个考核项目",
        "data": {
            "count": len(created_items),
            "total_weight": total_weight
        }
    }


@router.put("/{item_id}", response_model=dict)
async def update_assessment_item(
    item_id: int,
    item_data: AssessmentItemUpdate,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """更新考核项目"""
    item = db.query(AssessmentItem).filter(AssessmentItem.id == item_id).first()
    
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
            detail="无权修改该考核项目"
        )
    
    # 如果修改权重，检查总和
    if item_data.weight is not None:
        other_weight = db.query(func.sum(AssessmentItem.weight)).filter(
            AssessmentItem.course_id == item.course_id,
            AssessmentItem.id != item_id
        ).scalar() or 0
        
        if other_weight + item_data.weight > 100:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"权重总和不能超过100%，其他项目已有{other_weight}%"
            )
    
    # 更新字段
    update_data = item_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(item, field, value)
    
    db.commit()
    db.refresh(item)
    
    return {
        "code": 200,
        "message": "考核项目更新成功",
        "data": {
            "id": item.id,
            "name": item.name,
            "weight": item.weight
        }
    }


@router.delete("/{item_id}", response_model=dict)
async def delete_assessment_item(
    item_id: int,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """删除考核项目"""
    item = db.query(AssessmentItem).filter(AssessmentItem.id == item_id).first()
    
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
            detail="无权删除该考核项目"
        )
    
    db.delete(item)
    db.commit()
    
    return {
        "code": 200,
        "message": "考核项目删除成功",
        "data": None
    }
