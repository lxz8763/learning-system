"""
统计相关 API
"""
from datetime import date, timedelta
from typing import List
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from sqlalchemy import func

from app.core.database import get_db
from app.services.auth_service import get_current_user
from app.models.user import User
from app.models.learning import DailyTask
from app.models.word import UserWordRecord

router = APIRouter()


@router.get("/overview")
async def get_overview_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取学习概览统计"""
    from app.models.programming import UserExerciseRecord
    
    # 统计总学习单词数
    total_words = db.query(UserWordRecord).filter(
        UserWordRecord.user_id == current_user.id
    ).count()
    
    # 统计总复习次数
    total_reviews = db.query(func.sum(UserWordRecord.review_count)).filter(
        UserWordRecord.user_id == current_user.id
    ).scalar() or 0
    
    # 统计总学习时长（分钟）
    total_duration = db.query(func.sum(DailyTask.study_duration)).filter(
        DailyTask.user_id == current_user.id
    ).scalar() or 0
    
    # 统计编程练习数
    programming_exercises = db.query(UserExerciseRecord).filter(
        UserExerciseRecord.user_id == current_user.id
    ).count()
    
    # 计算正确率
    total_wrong = db.query(func.sum(UserWordRecord.wrong_count)).filter(
        UserWordRecord.user_id == current_user.id
    ).scalar() or 0
    
    accuracy = 0
    if total_reviews > 0:
        accuracy = round((1 - total_wrong / total_reviews) * 100, 1)
    
    return {
        "total_words_learned": total_words,
        "total_reviews": total_reviews,
        "total_study_duration": total_duration,
        "accuracy_rate": accuracy,
        "streak_days": current_user.streak_days,
        "programming_exercises": programming_exercises
    }


@router.get("/weekly")
async def get_weekly_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取最近一周的学习统计（用于折线图）"""
    today = date.today()
    week_ago = today - timedelta(days=6)
    
    # 查询最近7天的学习数据
    tasks = db.query(DailyTask).filter(
        DailyTask.user_id == current_user.id,
        DailyTask.date >= week_ago,
        DailyTask.date <= today
    ).all()
    
    # 构建日期到数据的映射
    task_map = {task.date: task for task in tasks}
    
    # 生成7天的数据
    result = []
    for i in range(7):
        current_date = week_ago + timedelta(days=i)
        task = task_map.get(current_date)
        result.append({
            "date": current_date.isoformat(),
            "words_learned": task.completed_words if task else 0,
            "words_reviewed": task.completed_review if task else 0,
            "study_duration": task.study_duration if task else 0
        })
    
    return result


@router.get("/monthly")
async def get_monthly_stats(
    year: int = Query(...),
    month: int = Query(..., ge=1, le=12),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取某月的学习统计（用于日历热力图）"""
    from calendar import monthrange
    
    # 获取该月的天数
    _, days_in_month = monthrange(year, month)
    start_date = date(year, month, 1)
    end_date = date(year, month, days_in_month)
    
    # 查询该月的学习数据
    tasks = db.query(DailyTask).filter(
        DailyTask.user_id == current_user.id,
        DailyTask.date >= start_date,
        DailyTask.date <= end_date
    ).all()
    
    # 构建返回数据
    result = []
    for task in tasks:
        result.append({
            "date": task.date.isoformat(),
            "has_checked_in": task.is_checked_in,
            "words_learned": task.completed_words,
            "study_duration": task.study_duration
        })
    
    return result


@router.get("/word-mastery")
async def get_word_mastery_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取单词掌握度分布（用于饼图）"""
    records = db.query(UserWordRecord).filter(
        UserWordRecord.user_id == current_user.id
    ).all()
    
    # 根据 ease_factor 和 repetitions 划分掌握度
    mastery_levels = {
        "精通": 0,      # ease_factor >= 2.5 且 repetitions >= 5
        "熟练": 0,      # ease_factor >= 2.0 且 repetitions >= 3
        "一般": 0,      # ease_factor >= 1.5
        "生疏": 0       # 其他
    }
    
    for record in records:
        if record.ease_factor >= 2.5 and record.repetitions >= 5:
            mastery_levels["精通"] += 1
        elif record.ease_factor >= 2.0 and record.repetitions >= 3:
            mastery_levels["熟练"] += 1
        elif record.ease_factor >= 1.5:
            mastery_levels["一般"] += 1
        else:
            mastery_levels["生疏"] += 1
    
    return [
        {"name": level, "value": count}
        for level, count in mastery_levels.items()
    ]


@router.get("/modules")
async def get_module_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取各个学习模块的统计数据"""
    from app.models.programming import UserExerciseRecord
    from app.models.learning import UserPracticeRecord
    
    # 单词学习统计
    word_records = db.query(UserWordRecord).filter(
        UserWordRecord.user_id == current_user.id
    ).all()
    
    words_learned = len(word_records)
    words_mastered = sum(1 for r in word_records if r.ease_factor >= 2.5 and r.repetitions >= 5)
    
    # 听力练习统计
    listening_records = db.query(UserPracticeRecord).filter(
        UserPracticeRecord.user_id == current_user.id,
        UserPracticeRecord.practice_type == 'listening'
    ).all()
    
    listening_count = len(listening_records)
    listening_duration = sum(r.duration or 0 for r in listening_records)
    
    # 阅读练习统计
    reading_records = db.query(UserPracticeRecord).filter(
        UserPracticeRecord.user_id == current_user.id,
        UserPracticeRecord.practice_type == 'reading'
    ).all()
    
    reading_count = len(reading_records)
    reading_total_score = sum(r.score or 0 for r in reading_records if r.score)
    reading_accuracy = round(reading_total_score / reading_count, 1) if reading_count > 0 else 0
    
    # 编程练习统计
    programming_records = db.query(UserExerciseRecord).filter(
        UserExerciseRecord.user_id == current_user.id
    ).all()
    
    programming_completed = len(programming_records)
    programming_passed = sum(1 for r in programming_records if r.is_passed)
    programming_pass_rate = round(programming_passed / programming_completed * 100, 1) if programming_completed > 0 else 0
    
    return {
        "words": {
            "learned": words_learned,
            "mastered": words_mastered
        },
        "listening": {
            "count": listening_count,
            "duration": listening_duration
        },
        "reading": {
            "count": reading_count,
            "accuracy": reading_accuracy
        },
        "programming": {
            "completed": programming_completed,
            "passRate": programming_pass_rate
        }
    }
