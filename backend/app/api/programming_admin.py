"""
编程学习管理模块 API
"""
from datetime import datetime
from typing import List, Optional, Any
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel

from app.core.database import get_db
from app.services.auth_service import get_current_user
from app.models.user import User
from app.models.programming import (
    ProgrammingLanguage,
    ProgrammingCourse,
    ProgrammingLesson,
    ProgrammingExercise,
    UserProgrammingProgress,
    UserExerciseRecord
)

router = APIRouter()


# ==================== Pydantic 模型 ====================

class LanguageCreate(BaseModel):
    name: str
    slug: str
    icon: str = "💻"
    color: str = "#409eff"
    description: Optional[str] = None
    difficulty: int = 1
    sort_order: int = 0


class LanguageUpdate(BaseModel):
    name: Optional[str] = None
    slug: Optional[str] = None
    icon: Optional[str] = None
    color: Optional[str] = None
    description: Optional[str] = None
    difficulty: Optional[int] = None
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None


class CourseCreate(BaseModel):
    language_id: int
    title: str
    description: Optional[str] = None
    level: str = "beginner"
    level_name: str = "入门"
    icon: str = "📖"
    sort_order: int = 0


class CourseUpdate(BaseModel):
    language_id: Optional[int] = None
    title: Optional[str] = None
    description: Optional[str] = None
    level: Optional[str] = None
    level_name: Optional[str] = None
    icon: Optional[str] = None
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None


class LessonCreate(BaseModel):
    course_id: int
    title: str
    content: Optional[str] = None
    code_example: Optional[str] = None
    key_points: Optional[List[str]] = None
    estimated_time: int = 15
    sort_order: int = 0


class LessonUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    code_example: Optional[str] = None
    key_points: Optional[List[str]] = None
    estimated_time: Optional[int] = None
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None


class ExerciseCreate(BaseModel):
    lesson_id: int
    type: str = "choice"
    title: str
    description: Optional[str] = None
    options: Optional[Any] = None
    answer: Optional[str] = None
    initial_code: Optional[str] = None
    test_cases: Optional[List[dict]] = None
    hint: Optional[str] = None
    solution: Optional[str] = None
    difficulty: int = 1
    points: int = 10
    sort_order: int = 0


class ExerciseUpdate(BaseModel):
    type: Optional[str] = None
    title: Optional[str] = None
    description: Optional[str] = None
    options: Optional[Any] = None
    answer: Optional[str] = None
    initial_code: Optional[str] = None
    test_cases: Optional[List[dict]] = None
    hint: Optional[str] = None
    solution: Optional[str] = None
    difficulty: Optional[int] = None
    points: Optional[int] = None
    sort_order: Optional[int] = None
    is_active: Optional[bool] = None


def check_admin(user: User):
    """检查用户是否为管理员"""
    if not user.is_admin:
        raise HTTPException(status_code=403, detail="需要管理员权限")


# ==================== 统计 API ====================

@router.get("/stats")
async def get_programming_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取编程学习统计数据"""
    check_admin(current_user)
    
    total_languages = db.query(func.count(ProgrammingLanguage.id)).scalar()
    total_courses = db.query(func.count(ProgrammingCourse.id)).scalar()
    total_lessons = db.query(func.count(ProgrammingLesson.id)).scalar()
    total_exercises = db.query(func.count(ProgrammingExercise.id)).scalar()
    
    # 学习人数（有学习记录的用户数）
    total_learners = db.query(func.count(func.distinct(UserProgrammingProgress.user_id))).scalar()
    
    return {
        "totalLanguages": total_languages,
        "totalCourses": total_courses,
        "totalLessons": total_lessons,
        "totalExercises": total_exercises,
        "totalLearners": total_learners
    }


# ==================== 语言管理 API ====================

@router.get("/languages")
async def get_languages(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取所有编程语言"""
    check_admin(current_user)
    
    languages = db.query(ProgrammingLanguage).order_by(ProgrammingLanguage.sort_order).all()
    
    result = []
    for lang in languages:
        course_count = db.query(func.count(ProgrammingCourse.id)).filter(
            ProgrammingCourse.language_id == lang.id
        ).scalar()
        
        result.append({
            "id": lang.id,
            "name": lang.name,
            "slug": lang.slug,
            "icon": lang.icon,
            "color": lang.color,
            "description": lang.description,
            "difficulty": lang.difficulty,
            "sort_order": lang.sort_order,
            "is_active": lang.is_active,
            "course_count": course_count
        })
    
    return result


@router.post("/languages")
async def create_language(
    data: LanguageCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建编程语言"""
    check_admin(current_user)
    
    # 检查 slug 是否已存在
    existing = db.query(ProgrammingLanguage).filter(
        ProgrammingLanguage.slug == data.slug
    ).first()
    if existing:
        raise HTTPException(status_code=400, detail="语言标识已存在")
    
    language = ProgrammingLanguage(**data.dict())
    db.add(language)
    db.commit()
    db.refresh(language)
    
    return {"id": language.id, "message": "创建成功"}


@router.put("/languages/{language_id}")
async def update_language(
    language_id: int,
    data: LanguageUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新编程语言"""
    check_admin(current_user)
    
    language = db.query(ProgrammingLanguage).filter(
        ProgrammingLanguage.id == language_id
    ).first()
    
    if not language:
        raise HTTPException(status_code=404, detail="语言不存在")
    
    update_data = data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(language, key, value)
    
    db.commit()
    
    return {"message": "更新成功"}


# ==================== 课程管理 API ====================

@router.get("/courses")
async def get_courses(
    language_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取课程列表"""
    check_admin(current_user)
    
    query = db.query(ProgrammingCourse)
    if language_id:
        query = query.filter(ProgrammingCourse.language_id == language_id)
    
    courses = query.order_by(ProgrammingCourse.sort_order).all()
    
    result = []
    for course in courses:
        lesson_count = db.query(func.count(ProgrammingLesson.id)).filter(
            ProgrammingLesson.course_id == course.id
        ).scalar()
        
        result.append({
            "id": course.id,
            "language_id": course.language_id,
            "title": course.title,
            "description": course.description,
            "level": course.level,
            "level_name": course.level_name,
            "icon": course.icon,
            "sort_order": course.sort_order,
            "is_active": course.is_active,
            "lesson_count": lesson_count
        })
    
    return result


@router.post("/courses")
async def create_course(
    data: CourseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建课程"""
    check_admin(current_user)
    
    course = ProgrammingCourse(**data.dict())
    db.add(course)
    db.commit()
    db.refresh(course)
    
    return {"id": course.id, "message": "创建成功"}


@router.put("/courses/{course_id}")
async def update_course(
    course_id: int,
    data: CourseUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新课程"""
    check_admin(current_user)
    
    course = db.query(ProgrammingCourse).filter(
        ProgrammingCourse.id == course_id
    ).first()
    
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在")
    
    update_data = data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(course, key, value)
    
    db.commit()
    
    return {"message": "更新成功"}


# ==================== 章节管理 API ====================

@router.get("/courses/{course_id}/lessons")
async def get_course_lessons(
    course_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取课程的章节列表"""
    check_admin(current_user)
    
    lessons = db.query(ProgrammingLesson).filter(
        ProgrammingLesson.course_id == course_id
    ).order_by(ProgrammingLesson.sort_order).all()
    
    result = []
    for lesson in lessons:
        exercise_count = db.query(func.count(ProgrammingExercise.id)).filter(
            ProgrammingExercise.lesson_id == lesson.id
        ).scalar()
        
        result.append({
            "id": lesson.id,
            "course_id": lesson.course_id,
            "title": lesson.title,
            "content": lesson.content,
            "code_example": lesson.code_example,
            "key_points": lesson.key_points,
            "estimated_time": lesson.estimated_time,
            "sort_order": lesson.sort_order,
            "is_active": lesson.is_active,
            "exercise_count": exercise_count
        })
    
    return result


@router.get("/lessons")
async def get_all_lessons(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取所有章节列表（用于下拉选择）"""
    check_admin(current_user)
    
    lessons = db.query(ProgrammingLesson).order_by(
        ProgrammingLesson.course_id,
        ProgrammingLesson.sort_order
    ).all()
    
    return [
        {
            "id": lesson.id,
            "course_id": lesson.course_id,
            "title": lesson.title
        }
        for lesson in lessons
    ]


@router.post("/lessons")
async def create_lesson(
    data: LessonCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建章节"""
    check_admin(current_user)
    
    lesson = ProgrammingLesson(**data.dict())
    db.add(lesson)
    db.commit()
    db.refresh(lesson)
    
    return {"id": lesson.id, "message": "创建成功"}


@router.put("/lessons/{lesson_id}")
async def update_lesson(
    lesson_id: int,
    data: LessonUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新章节"""
    check_admin(current_user)
    
    lesson = db.query(ProgrammingLesson).filter(
        ProgrammingLesson.id == lesson_id
    ).first()
    
    if not lesson:
        raise HTTPException(status_code=404, detail="章节不存在")
    
    update_data = data.dict(exclude_unset=True)
    for key, value in update_data.items():
        setattr(lesson, key, value)
    
    db.commit()
    
    return {"message": "更新成功"}


@router.delete("/lessons/{lesson_id}")
async def delete_lesson(
    lesson_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除章节"""
    check_admin(current_user)
    
    lesson = db.query(ProgrammingLesson).filter(
        ProgrammingLesson.id == lesson_id
    ).first()
    
    if not lesson:
        raise HTTPException(status_code=404, detail="章节不存在")
    
    # 删除相关练习题
    db.query(ProgrammingExercise).filter(
        ProgrammingExercise.lesson_id == lesson_id
    ).delete()
    
    # 删除相关进度
    db.query(UserProgrammingProgress).filter(
        UserProgrammingProgress.lesson_id == lesson_id
    ).delete()
    
    db.delete(lesson)
    db.commit()
    
    return {"message": "删除成功"}


# ==================== 练习题管理 API ====================

@router.get("/exercises")
async def get_exercises(
    lesson_id: int,
    type: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取练习题列表"""
    check_admin(current_user)
    
    query = db.query(ProgrammingExercise).filter(
        ProgrammingExercise.lesson_id == lesson_id
    )
    
    if type:
        query = query.filter(ProgrammingExercise.type == type)
    
    exercises = query.order_by(ProgrammingExercise.sort_order).all()
    
    result = []
    for ex in exercises:
        # 处理选项格式
        options = ex.options
        if isinstance(options, list) and len(options) > 0:
            # 如果是字符串列表格式 ["A. xxx", "B. yyy"]，保持原样
            # 如果是对象列表格式，也保持原样
            pass
        
        result.append({
            "id": ex.id,
            "lesson_id": ex.lesson_id,
            "type": ex.type,
            "title": ex.title,
            "description": ex.description,
            "options": options,
            "answer": ex.answer,
            "initial_code": ex.initial_code,
            "test_cases": ex.test_cases,
            "hint": ex.hint,
            "solution": ex.solution,
            "difficulty": ex.difficulty,
            "points": ex.points,
            "sort_order": ex.sort_order,
            "is_active": ex.is_active
        })
    
    return result


@router.post("/exercises")
async def create_exercise(
    data: ExerciseCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建练习题"""
    check_admin(current_user)
    
    # 处理选项格式
    options = data.options
    if data.type == "choice" and isinstance(options, list):
        # 转换为标准格式 ["A. xxx", "B. yyy"]
        formatted_options = []
        for idx, opt in enumerate(options):
            if isinstance(opt, str) and opt.strip():
                key = chr(65 + idx)  # A, B, C, D...
                if not opt.startswith(f"{key}."):
                    formatted_options.append(f"{key}. {opt}")
                else:
                    formatted_options.append(opt)
        options = formatted_options if formatted_options else None
    
    exercise_data = data.dict()
    exercise_data['options'] = options
    
    exercise = ProgrammingExercise(**exercise_data)
    db.add(exercise)
    db.commit()
    db.refresh(exercise)
    
    return {"id": exercise.id, "message": "创建成功"}


@router.put("/exercises/{exercise_id}")
async def update_exercise(
    exercise_id: int,
    data: ExerciseUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新练习题"""
    check_admin(current_user)
    
    exercise = db.query(ProgrammingExercise).filter(
        ProgrammingExercise.id == exercise_id
    ).first()
    
    if not exercise:
        raise HTTPException(status_code=404, detail="练习题不存在")
    
    update_data = data.dict(exclude_unset=True)
    
    # 处理选项格式
    if 'options' in update_data and update_data.get('type', exercise.type) == "choice":
        options = update_data['options']
        if isinstance(options, list):
            formatted_options = []
            for idx, opt in enumerate(options):
                if isinstance(opt, str) and opt.strip():
                    key = chr(65 + idx)
                    if not opt.startswith(f"{key}."):
                        formatted_options.append(f"{key}. {opt}")
                    else:
                        formatted_options.append(opt)
            update_data['options'] = formatted_options if formatted_options else None
    
    for key, value in update_data.items():
        setattr(exercise, key, value)
    
    db.commit()
    
    return {"message": "更新成功"}


@router.delete("/exercises/{exercise_id}")
async def delete_exercise(
    exercise_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除练习题"""
    check_admin(current_user)
    
    exercise = db.query(ProgrammingExercise).filter(
        ProgrammingExercise.id == exercise_id
    ).first()
    
    if not exercise:
        raise HTTPException(status_code=404, detail="练习题不存在")
    
    # 删除相关答题记录
    db.query(UserExerciseRecord).filter(
        UserExerciseRecord.exercise_id == exercise_id
    ).delete()
    
    db.delete(exercise)
    db.commit()
    
    return {"message": "删除成功"}
