"""
初始化数据脚本 - 可用于创建测试数据
"""
from sqlalchemy.orm import Session
from ..models.user import User
from ..models.course import Course, CourseStudent
from ..models.assessment import AssessmentItem
from ..models.grade import Grade
from .security import get_password_hash


def init_test_data(db: Session):
    """初始化测试数据"""
    
    # 检查是否已有数据
    existing_user = db.query(User).first()
    if existing_user:
        print("数据库已有数据，跳过初始化")
        return
    
    # 创建教师
    teacher1 = User(
        username="teacher001",
        password_hash=get_password_hash("123456"),
        name="张老师",
        email="teacher001@example.com",
        role="teacher"
    )
    teacher2 = User(
        username="teacher002",
        password_hash=get_password_hash("123456"),
        name="李老师",
        email="teacher002@example.com",
        role="teacher"
    )
    db.add_all([teacher1, teacher2])
    db.flush()
    
    # 创建学生
    students = []
    for i in range(1, 6):
        student = User(
            username=f"202500100{i}",
            password_hash=get_password_hash("123456"),
            name=f"学生{i}",
            email=f"student{i}@example.com",
            role="student"
        )
        students.append(student)
    db.add_all(students)
    db.flush()
    
    # 创建课程
    course1 = Course(
        name="Python程序设计",
        code="CS101",
        teacher_id=teacher1.id,
        semester="2025-2025-1",
        description="Python编程基础课程",
        credits=3
    )
    course2 = Course(
        name="数据库原理",
        code="CS102",
        teacher_id=teacher1.id,
        semester="2025-2025-1",
        description="MySQL数据库基础",
        credits=4
    )
    db.add_all([course1, course2])
    db.flush()
    
    # 添加学生到课程
    for student in students:
        cs1 = CourseStudent(course_id=course1.id, student_id=student.id)
        db.add(cs1)
        if student.id % 2 == 0:  # 偶数学号的学生选修课程2
            cs2 = CourseStudent(course_id=course2.id, student_id=student.id)
            db.add(cs2)
    db.flush()
    
    # 创建考核项目
    items1 = [
        AssessmentItem(course_id=course1.id, name="平时作业", weight=20, type="homework", order_num=1),
        AssessmentItem(course_id=course1.id, name="实验报告", weight=20, type="lab", order_num=2),
        AssessmentItem(course_id=course1.id, name="期中考试", weight=20, type="exam", order_num=3),
        AssessmentItem(course_id=course1.id, name="期末考试", weight=40, type="exam", order_num=4),
    ]
    db.add_all(items1)
    db.flush()
    
    # 添加成绩
    import random
    for student in students:
        for item in items1:
            grade = Grade(
                student_id=student.id,
                assessment_item_id=item.id,
                score=random.randint(60, 100)
            )
            db.add(grade)
    
    db.commit()
    print("测试数据初始化完成！")


if __name__ == "__main__":
    from ..core.database import SessionLocal
    db = SessionLocal()
    try:
        init_test_data(db)
    finally:
        db.close()
