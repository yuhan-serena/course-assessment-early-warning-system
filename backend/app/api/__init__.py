# API 路由模块
from fastapi import APIRouter
from .auth import router as auth_router
from .courses import router as courses_router
from .assessments import router as assessments_router
from .students import router as students_router
from .grades import router as grades_router
from .analysis import router as analysis_router
from .warnings import router as warnings_router
from .templates import router as templates_router
from .messages import router as messages_router
from .attendance import router as attendance_router
from .evaluations import router as evaluations_router

api_router = APIRouter()

api_router.include_router(auth_router, prefix="/auth", tags=["认证"])
api_router.include_router(courses_router, prefix="/courses", tags=["课程管理"])
api_router.include_router(assessments_router, prefix="/assessments", tags=["考核项目"])
api_router.include_router(students_router, prefix="/students", tags=["学生管理"])
api_router.include_router(grades_router, prefix="/grades", tags=["成绩管理"])
api_router.include_router(analysis_router, prefix="/analysis", tags=["学情分析"])
api_router.include_router(warnings_router, prefix="/warnings", tags=["预警系统"])
api_router.include_router(templates_router, prefix="/templates", tags=["考核模板"])
api_router.include_router(messages_router, prefix="/messages", tags=["消息通知"])
api_router.include_router(evaluations_router, prefix="/evaluations", tags=["教师评语"])
api_router.include_router(attendance_router)
