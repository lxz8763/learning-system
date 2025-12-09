"""
编程学习模块 API
"""
from datetime import datetime
from typing import List, Optional, Union, Any
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from pydantic import BaseModel

from app.core.database import get_db
from app.services.auth_service import get_current_user, get_current_user_optional
from app.models.user import User
from app.models.programming import (
    ProgrammingLanguage,
    ProgrammingCourse,
    ProgrammingLesson,
    ProgrammingExercise,
    UserProgrammingProgress,
    UserExerciseRecord
)
from app.services.code_executor import CodeExecutor

router = APIRouter()


# ==================== Pydantic 模型 ====================

class LanguageResponse(BaseModel):
    id: int
    name: str
    slug: str
    icon: str
    color: str
    description: Optional[str]
    difficulty: int
    course_count: Optional[int] = 0
    user_progress: Optional[int] = 0
    
    class Config:
        from_attributes = True


class CourseResponse(BaseModel):
    id: int
    language_id: int
    title: str
    description: Optional[str]
    level: str
    level_name: str
    icon: str
    lesson_count: Optional[int] = 0
    user_progress: Optional[int] = 0
    
    class Config:
        from_attributes = True


class LessonResponse(BaseModel):
    id: int
    course_id: int
    title: str
    content: Optional[str]
    code_example: Optional[str]
    key_points: Optional[List[str]]
    estimated_time: int
    sort_order: int
    is_completed: Optional[bool] = False
    
    class Config:
        from_attributes = True


class LessonListResponse(BaseModel):
    id: int
    course_id: int
    title: str
    estimated_time: int
    sort_order: int
    is_completed: Optional[bool] = False
    
    class Config:
        from_attributes = True


class ExerciseResponse(BaseModel):
    id: int
    lesson_id: int
    type: str
    title: str
    description: Optional[str]
    options: Optional[Any]  # 支持字符串列表或字典列表
    initial_code: Optional[str]
    test_cases: Optional[List[dict]]
    hint: Optional[str]
    difficulty: int
    points: int
    
    class Config:
        from_attributes = True


class SubmitAnswerRequest(BaseModel):
    answer: str


class ExerciseResultResponse(BaseModel):
    is_correct: bool
    score: int
    correct_answer: Optional[str] = None
    solution: Optional[str] = None
    message: str


class UpdateProgressRequest(BaseModel):
    lesson_id: int
    completed: bool = False


# ==================== 语言相关 API ====================

@router.get("/languages", response_model=List[LanguageResponse])
async def get_languages(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取所有编程语言列表"""
    languages = db.query(ProgrammingLanguage).filter(
        ProgrammingLanguage.is_active == True
    ).order_by(ProgrammingLanguage.sort_order).all()
    
    result = []
    for lang in languages:
        # 获取课程数量
        course_count = db.query(ProgrammingCourse).filter(
            ProgrammingCourse.language_id == lang.id,
            ProgrammingCourse.is_active == True
        ).count()
        
        # 获取用户进度
        progress = db.query(UserProgrammingProgress).filter(
            UserProgrammingProgress.user_id == current_user.id,
            UserProgrammingProgress.language_id == lang.id,
            UserProgrammingProgress.course_id == None
        ).first()
        
        result.append({
            "id": lang.id,
            "name": lang.name,
            "slug": lang.slug,
            "icon": lang.icon,
            "color": lang.color,
            "description": lang.description,
            "difficulty": lang.difficulty,
            "course_count": course_count,
            "user_progress": progress.progress_percent if progress else 0
        })
    
    return result


@router.get("/languages/{slug}", response_model=LanguageResponse)
async def get_language(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取单个编程语言详情"""
    lang = db.query(ProgrammingLanguage).filter(
        ProgrammingLanguage.slug == slug,
        ProgrammingLanguage.is_active == True
    ).first()
    
    if not lang:
        raise HTTPException(status_code=404, detail="语言不存在")
    
    course_count = db.query(ProgrammingCourse).filter(
        ProgrammingCourse.language_id == lang.id,
        ProgrammingCourse.is_active == True
    ).count()
    
    progress = db.query(UserProgrammingProgress).filter(
        UserProgrammingProgress.user_id == current_user.id,
        UserProgrammingProgress.language_id == lang.id,
        UserProgrammingProgress.course_id == None
    ).first()
    
    return {
        "id": lang.id,
        "name": lang.name,
        "slug": lang.slug,
        "icon": lang.icon,
        "color": lang.color,
        "description": lang.description,
        "difficulty": lang.difficulty,
        "course_count": course_count,
        "user_progress": progress.progress_percent if progress else 0
    }


# ==================== 课程相关 API ====================

@router.get("/languages/{slug}/courses", response_model=List[CourseResponse])
async def get_courses(
    slug: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取某语言的所有课程"""
    lang = db.query(ProgrammingLanguage).filter(
        ProgrammingLanguage.slug == slug
    ).first()
    
    if not lang:
        raise HTTPException(status_code=404, detail="语言不存在")
    
    courses = db.query(ProgrammingCourse).filter(
        ProgrammingCourse.language_id == lang.id,
        ProgrammingCourse.is_active == True
    ).order_by(ProgrammingCourse.sort_order).all()
    
    result = []
    for course in courses:
        lesson_count = db.query(ProgrammingLesson).filter(
            ProgrammingLesson.course_id == course.id,
            ProgrammingLesson.is_active == True
        ).count()
        
        progress = db.query(UserProgrammingProgress).filter(
            UserProgrammingProgress.user_id == current_user.id,
            UserProgrammingProgress.course_id == course.id
        ).first()
        
        result.append({
            "id": course.id,
            "language_id": course.language_id,
            "title": course.title,
            "description": course.description,
            "level": course.level,
            "level_name": course.level_name,
            "icon": course.icon,
            "lesson_count": lesson_count,
            "user_progress": progress.progress_percent if progress else 0
        })
    
    return result


@router.get("/courses/{course_id}", response_model=CourseResponse)
async def get_course(
    course_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取课程详情"""
    course = db.query(ProgrammingCourse).filter(
        ProgrammingCourse.id == course_id,
        ProgrammingCourse.is_active == True
    ).first()
    
    if not course:
        raise HTTPException(status_code=404, detail="课程不存在")
    
    lesson_count = db.query(ProgrammingLesson).filter(
        ProgrammingLesson.course_id == course.id,
        ProgrammingLesson.is_active == True
    ).count()
    
    progress = db.query(UserProgrammingProgress).filter(
        UserProgrammingProgress.user_id == current_user.id,
        UserProgrammingProgress.course_id == course.id
    ).first()
    
    return {
        "id": course.id,
        "language_id": course.language_id,
        "title": course.title,
        "description": course.description,
        "level": course.level,
        "level_name": course.level_name,
        "icon": course.icon,
        "lesson_count": lesson_count,
        "user_progress": progress.progress_percent if progress else 0
    }


# ==================== 章节相关 API ====================

@router.get("/courses/{course_id}/lessons", response_model=List[LessonListResponse])
async def get_lessons(
    course_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取课程的所有章节"""
    lessons = db.query(ProgrammingLesson).filter(
        ProgrammingLesson.course_id == course_id,
        ProgrammingLesson.is_active == True
    ).order_by(ProgrammingLesson.sort_order).all()
    
    # 获取用户已完成的章节
    completed_lessons = db.query(UserProgrammingProgress.lesson_id).filter(
        UserProgrammingProgress.user_id == current_user.id,
        UserProgrammingProgress.course_id == course_id,
        UserProgrammingProgress.lesson_id != None,
        UserProgrammingProgress.status == "completed"
    ).all()
    completed_ids = {p.lesson_id for p in completed_lessons}
    
    result = []
    for lesson in lessons:
        result.append({
            "id": lesson.id,
            "course_id": lesson.course_id,
            "title": lesson.title,
            "estimated_time": lesson.estimated_time,
            "sort_order": lesson.sort_order,
            "is_completed": lesson.id in completed_ids
        })
    
    return result


@router.get("/lessons/{lesson_id}", response_model=LessonResponse)
async def get_lesson(
    lesson_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取章节详情"""
    lesson = db.query(ProgrammingLesson).filter(
        ProgrammingLesson.id == lesson_id,
        ProgrammingLesson.is_active == True
    ).first()
    
    if not lesson:
        raise HTTPException(status_code=404, detail="章节不存在")
    
    # 检查是否已完成
    progress = db.query(UserProgrammingProgress).filter(
        UserProgrammingProgress.user_id == current_user.id,
        UserProgrammingProgress.lesson_id == lesson_id,
        UserProgrammingProgress.status == "completed"
    ).first()
    
    return {
        "id": lesson.id,
        "course_id": lesson.course_id,
        "title": lesson.title,
        "content": lesson.content,
        "code_example": lesson.code_example,
        "key_points": lesson.key_points,
        "estimated_time": lesson.estimated_time,
        "sort_order": lesson.sort_order,
        "is_completed": progress is not None
    }


# ==================== 练习题相关 API ====================

@router.get("/lessons/{lesson_id}/exercises", response_model=List[ExerciseResponse])
async def get_exercises(
    lesson_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取章节的练习题"""
    exercises = db.query(ProgrammingExercise).filter(
        ProgrammingExercise.lesson_id == lesson_id,
        ProgrammingExercise.is_active == True
    ).order_by(ProgrammingExercise.sort_order).all()
    
    return exercises


@router.get("/exercises/{exercise_id}", response_model=ExerciseResponse)
async def get_exercise(
    exercise_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取练习题详情"""
    exercise = db.query(ProgrammingExercise).filter(
        ProgrammingExercise.id == exercise_id,
        ProgrammingExercise.is_active == True
    ).first()
    
    if not exercise:
        raise HTTPException(status_code=404, detail="练习题不存在")
    
    return exercise


@router.post("/exercises/{exercise_id}/submit", response_model=ExerciseResultResponse)
async def submit_exercise(
    exercise_id: int,
    data: SubmitAnswerRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """提交练习答案"""
    exercise = db.query(ProgrammingExercise).filter(
        ProgrammingExercise.id == exercise_id
    ).first()
    
    if not exercise:
        raise HTTPException(status_code=404, detail="练习题不存在")
    
    is_correct = False
    score = 0
    message = ""
    
    if exercise.type == "choice":
        # 选择题
        is_correct = data.answer.strip().upper() == exercise.answer.strip().upper()
        score = exercise.points if is_correct else 0
        message = "回答正确！" if is_correct else "回答错误，请再试试"
        
    elif exercise.type == "fill":
        # 填空题
        is_correct = data.answer.strip() == exercise.answer.strip()
        score = exercise.points if is_correct else 0
        message = "回答正确！" if is_correct else "回答错误，请再试试"
        
    elif exercise.type == "code":
        # 编程题 - 执行代码并验证结果
        # 获取语言信息
        lesson = exercise.lesson
        course = lesson.course
        language = course.language
        lang_slug = language.slug  # python, c, cpp, java
        
        # 获取测试用例
        test_cases = exercise.test_cases or []
        
        if not test_cases:
            # 没有测试用例，只验证代码能否运行
            executor = CodeExecutor()
            result = executor.execute(data.answer, lang_slug)
            if result.success:
                is_correct = True
                score = exercise.points
                message = f"代码运行成功！\n输出：{result.output[:200]}"
            else:
                is_correct = False
                score = 0
                message = f"代码运行失败：{result.error[:200]}"
        else:
            # 有测试用例，逐个验证
            executor = CodeExecutor()
            passed_count = 0
            failed_cases = []
            
            for i, case in enumerate(test_cases):
                test_input = case.get('input', '')
                # 支持 expected 或 expected_output 字段
                expected = case.get('expected', case.get('expected_output', '')).strip()
                
                result = executor.execute(data.answer, lang_slug, test_input)
                
                if result.success:
                    actual = result.output.strip()
                    if actual == expected:
                        passed_count += 1
                    else:
                        failed_cases.append({
                            'case': i + 1,
                            'input': test_input,
                            'expected': expected,
                            'actual': actual
                        })
                else:
                    failed_cases.append({
                        'case': i + 1,
                        'input': test_input,
                        'error': result.error[:100]
                    })
            
            if passed_count == len(test_cases):
                is_correct = True
                score = exercise.points
                message = f"✓ 所有测试用例通过！({passed_count}/{len(test_cases)})"
            else:
                is_correct = False
                score = 0
                first_fail = failed_cases[0]
                if 'error' in first_fail:
                    message = f"✗ 测试用例 {first_fail['case']} 运行出错：{first_fail['error']}"
                else:
                    message = f"✗ 测试用例 {first_fail['case']} 未通过\n输入：{first_fail['input'] or '(无)'}\n期望：{first_fail['expected']}\n实际：{first_fail['actual']}"
    
    # 记录用户答题
    existing_record = db.query(UserExerciseRecord).filter(
        UserExerciseRecord.user_id == current_user.id,
        UserExerciseRecord.exercise_id == exercise_id
    ).first()
    
    if existing_record:
        existing_record.user_answer = data.answer
        existing_record.is_correct = is_correct
        existing_record.score = max(existing_record.score, score)
        existing_record.attempts += 1
        existing_record.completed_at = datetime.utcnow()
    else:
        record = UserExerciseRecord(
            user_id=current_user.id,
            exercise_id=exercise_id,
            user_answer=data.answer,
            is_correct=is_correct,
            score=score
        )
        db.add(record)
    
    db.commit()
    
    return {
        "is_correct": is_correct,
        "score": score,
        "correct_answer": exercise.answer if not is_correct else None,
        "solution": exercise.solution if not is_correct else None,
        "message": message
    }


# ==================== 进度相关 API ====================

@router.post("/progress/update")
async def update_progress(
    data: UpdateProgressRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新学习进度"""
    lesson = db.query(ProgrammingLesson).filter(
        ProgrammingLesson.id == data.lesson_id
    ).first()
    
    if not lesson:
        raise HTTPException(status_code=404, detail="章节不存在")
    
    course = db.query(ProgrammingCourse).filter(
        ProgrammingCourse.id == lesson.course_id
    ).first()
    
    # 更新章节进度
    lesson_progress = db.query(UserProgrammingProgress).filter(
        UserProgrammingProgress.user_id == current_user.id,
        UserProgrammingProgress.lesson_id == data.lesson_id
    ).first()
    
    if lesson_progress:
        if data.completed:
            lesson_progress.status = "completed"
            lesson_progress.completed_at = datetime.utcnow()
    else:
        lesson_progress = UserProgrammingProgress(
            user_id=current_user.id,
            language_id=course.language_id,
            course_id=course.id,
            lesson_id=data.lesson_id,
            status="completed" if data.completed else "in_progress",
            started_at=datetime.utcnow(),
            completed_at=datetime.utcnow() if data.completed else None
        )
        db.add(lesson_progress)
    
    # 更新课程进度
    total_lessons = db.query(ProgrammingLesson).filter(
        ProgrammingLesson.course_id == course.id,
        ProgrammingLesson.is_active == True
    ).count()
    
    completed_lessons = db.query(UserProgrammingProgress).filter(
        UserProgrammingProgress.user_id == current_user.id,
        UserProgrammingProgress.course_id == course.id,
        UserProgrammingProgress.lesson_id != None,
        UserProgrammingProgress.status == "completed"
    ).count()
    
    course_progress = db.query(UserProgrammingProgress).filter(
        UserProgrammingProgress.user_id == current_user.id,
        UserProgrammingProgress.course_id == course.id,
        UserProgrammingProgress.lesson_id == None
    ).first()
    
    progress_percent = int((completed_lessons / total_lessons) * 100) if total_lessons > 0 else 0
    
    if course_progress:
        course_progress.progress_percent = progress_percent
        course_progress.last_lesson_id = data.lesson_id
        course_progress.status = "completed" if progress_percent == 100 else "in_progress"
    else:
        course_progress = UserProgrammingProgress(
            user_id=current_user.id,
            language_id=course.language_id,
            course_id=course.id,
            lesson_id=None,
            status="in_progress",
            progress_percent=progress_percent,
            last_lesson_id=data.lesson_id,
            started_at=datetime.utcnow()
        )
        db.add(course_progress)
    
    db.commit()
    
    return {
        "message": "进度已更新",
        "course_progress": progress_percent
    }


@router.get("/progress/stats")
async def get_progress_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取学习统计"""
    # 学习的语言数（统计用户有进度记录的不同语言）
    languages_learning = db.query(UserProgrammingProgress.language_id).filter(
        UserProgrammingProgress.user_id == current_user.id
    ).distinct().count()
    
    # 完成的课程数
    courses_completed = db.query(UserProgrammingProgress).filter(
        UserProgrammingProgress.user_id == current_user.id,
        UserProgrammingProgress.course_id != None,
        UserProgrammingProgress.lesson_id == None,
        UserProgrammingProgress.status == "completed"
    ).count()
    
    # 完成的章节数
    lessons_completed = db.query(UserProgrammingProgress).filter(
        UserProgrammingProgress.user_id == current_user.id,
        UserProgrammingProgress.lesson_id != None,
        UserProgrammingProgress.status == "completed"
    ).count()
    
    # 练习题正确数
    exercises_correct = db.query(UserExerciseRecord).filter(
        UserExerciseRecord.user_id == current_user.id,
        UserExerciseRecord.is_correct == True
    ).count()
    
    # 总学习时间
    total_time = db.query(func.sum(UserProgrammingProgress.study_time)).filter(
        UserProgrammingProgress.user_id == current_user.id
    ).scalar() or 0
    
    return {
        "languages_learning": languages_learning,
        "courses_completed": courses_completed,
        "lessons_completed": lessons_completed,
        "exercises_correct": exercises_correct,
        "total_study_time": total_time
    }


# ==================== 代码执行 API ====================

class RunCodeRequest(BaseModel):
    code: str
    language: str = "python"


class RunCodeResponse(BaseModel):
    success: bool
    output: str
    error: str
    execution_time: float


@router.post("/code/run", response_model=RunCodeResponse)
async def run_code(
    data: RunCodeRequest,
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """运行用户代码（登录可选）"""
    from app.services.code_executor import CodeExecutor
    
    # 代码长度限制
    if len(data.code) > 10000:
        return RunCodeResponse(
            success=False,
            output="",
            error="代码长度超过限制（最大10000字符）",
            execution_time=0
        )
    
    # 空代码检查
    if not data.code.strip():
        return RunCodeResponse(
            success=False,
            output="",
            error="请输入代码",
            execution_time=0
        )
    
    # 执行代码
    result = CodeExecutor.execute(data.code, data.language)
    
    return RunCodeResponse(
        success=result.success,
        output=result.output,
        error=result.error,
        execution_time=result.execution_time
    )
