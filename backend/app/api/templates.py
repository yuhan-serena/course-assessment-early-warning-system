"""
考核模板API路由
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List

from ..core.database import get_db
from ..core.security import get_current_teacher
from ..models.user import User
from ..models.course import Course
from ..models.assessment import AssessmentItem, AssessmentTemplate
from ..schemas.assessment import AssessmentTemplateCreate, ApplyTemplateRequest

router = APIRouter()


@router.get("", response_model=dict)
async def get_templates(
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """获取教师的考核模板列表"""
    templates = db.query(AssessmentTemplate).filter(
        AssessmentTemplate.teacher_id == current_user.id
    ).order_by(AssessmentTemplate.created_at.desc()).all()
    
    return {
        "code": 200,
        "message": "success",
        "data": [
            {
                "id": t.id,
                "name": t.name,
                "description": t.description,
                "items_config": t.items_config,
                "created_at": t.created_at.isoformat()
            }
            for t in templates
        ]
    }


@router.post("", response_model=dict)
async def create_template(
    template_data: AssessmentTemplateCreate,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """创建考核模板"""
    # 验证权重总和
    total_weight = sum(item.get("weight", 0) for item in template_data.items_config)
    if total_weight != 100:
        raise HTTPException(
            status_code=400,
            detail=f"权重总和必须等于100%，当前为{total_weight}%"
        )
    
    new_template = AssessmentTemplate(
        teacher_id=current_user.id,
        name=template_data.name,
        description=template_data.description,
        items_config=template_data.items_config
    )
    
    db.add(new_template)
    db.commit()
    db.refresh(new_template)
    
    return {
        "code": 200,
        "message": "模板创建成功",
        "data": {
            "id": new_template.id,
            "name": new_template.name
        }
    }


@router.post("/from-course/{course_id}", response_model=dict)
async def create_template_from_course(
    course_id: int,
    template_name: str,
    description: str = None,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """从现有课程创建模板"""
    course = db.query(Course).filter(
        Course.id == course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在或无权访问")
    
    # 获取课程考核项
    items = db.query(AssessmentItem).filter(
        AssessmentItem.course_id == course_id
    ).order_by(AssessmentItem.order_num).all()
    
    if not items:
        raise HTTPException(status_code=400, detail="该课程没有考核项目")
    
    # 构建模板配置
    items_config = [
        {
            "name": item.name,
            "weight": item.weight,
            "type": item.type,
            "max_score": item.max_score,
            "target_score": item.target_score,
            "description": item.description
        }
        for item in items
    ]
    
    new_template = AssessmentTemplate(
        teacher_id=current_user.id,
        name=template_name,
        description=description or f"从课程《{course.name}》创建",
        items_config=items_config
    )
    
    db.add(new_template)
    db.commit()
    db.refresh(new_template)
    
    return {
        "code": 200,
        "message": "模板创建成功",
        "data": {
            "id": new_template.id,
            "name": new_template.name
        }
    }


@router.post("/apply", response_model=dict)
async def apply_template_to_course(
    request: ApplyTemplateRequest,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """应用模板到课程（继承考核方式）"""
    # 验证模板
    template = db.query(AssessmentTemplate).filter(
        AssessmentTemplate.id == request.template_id,
        AssessmentTemplate.teacher_id == current_user.id
    ).first()
    
    if not template:
        raise HTTPException(status_code=404, detail="模板不存在或无权使用")
    
    # 验证课程
    course = db.query(Course).filter(
        Course.id == request.course_id,
        Course.teacher_id == current_user.id
    ).first()
    
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在或无权操作")
    
    # 删除现有考核项目
    db.query(AssessmentItem).filter(
        AssessmentItem.course_id == request.course_id
    ).delete()
    
    # 创建新的考核项目
    for idx, item_config in enumerate(template.items_config):
        new_item = AssessmentItem(
            course_id=request.course_id,
            name=item_config.get("name"),
            weight=item_config.get("weight"),
            type=item_config.get("type"),
            max_score=item_config.get("max_score", 100),
            target_score=item_config.get("target_score"),
            description=item_config.get("description"),
            order_num=idx + 1
        )
        db.add(new_item)
    
    db.commit()
    
    return {
        "code": 200,
        "message": f"已成功应用模板《{template.name}》到课程",
        "data": {
            "items_count": len(template.items_config)
        }
    }


@router.delete("/{template_id}", response_model=dict)
async def delete_template(
    template_id: int,
    current_user: User = Depends(get_current_teacher),
    db: Session = Depends(get_db)
):
    """删除模板"""
    template = db.query(AssessmentTemplate).filter(
        AssessmentTemplate.id == template_id,
        AssessmentTemplate.teacher_id == current_user.id
    ).first()
    
    if not template:
        raise HTTPException(status_code=404, detail="模板不存在或无权删除")
    
    db.delete(template)
    db.commit()
    
    return {
        "code": 200,
        "message": "模板删除成功",
        "data": None
    }
