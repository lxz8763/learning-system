"""
用户相关 API
"""
from datetime import date
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import func
import os
import uuid

from app.core.database import get_db
from app.core.security import verify_password, get_password_hash
from app.services.auth_service import get_current_user
from app.models.user import User
from app.models.learning import Note, DailyTask
from app.models.word import UserWordRecord
from app.schemas.user import UserResponse, UserUpdate, PasswordChange, UserStats

router = APIRouter()

# 头像存储目录
AVATAR_DIR = "static/avatars"
os.makedirs(AVATAR_DIR, exist_ok=True)


@router.get("/me", response_model=UserResponse)
async def get_current_user_info(current_user: User = Depends(get_current_user)):
    """获取当前用户信息"""
    return current_user


@router.put("/me", response_model=UserResponse)
async def update_user_info(
    user_data: UserUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新用户信息"""
    update_data = user_data.model_dump(exclude_unset=True)
    
    for field, value in update_data.items():
        if value is not None:
            setattr(current_user, field, value)
    
    db.commit()
    db.refresh(current_user)
    return current_user


@router.post("/me/avatar")
async def upload_avatar(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """上传用户头像"""
    # 检查文件类型
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="只能上传图片文件")
    
    # 生成唯一文件名
    ext = file.filename.split('.')[-1] if '.' in file.filename else 'png'
    filename = f"{current_user.id}_{uuid.uuid4().hex[:8]}.{ext}"
    filepath = os.path.join(AVATAR_DIR, filename)
    
    # 删除旧头像
    if current_user.avatar and current_user.avatar.startswith('/static/avatars/'):
        old_path = current_user.avatar.lstrip('/')
        if os.path.exists(old_path):
            os.remove(old_path)
    
    # 保存新头像
    with open(filepath, "wb") as f:
        content = await file.read()
        f.write(content)
    
    # 更新用户头像URL
    avatar_url = f"/{filepath}"
    current_user.avatar = avatar_url
    db.commit()
    
    return {"avatar": avatar_url}


@router.put("/me/password")
async def change_password(
    password_data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """修改密码"""
    # 验证旧密码
    if not verify_password(password_data.old_password, current_user.password_hash):
        raise HTTPException(status_code=400, detail="原密码错误")
    
    # 检查新密码长度
    if len(password_data.new_password) < 6:
        raise HTTPException(status_code=400, detail="新密码长度至少6位")
    
    # 更新密码
    current_user.password_hash = get_password_hash(password_data.new_password)
    db.commit()
    
    return {"message": "密码修改成功"}


@router.get("/me/stats", response_model=UserStats)
async def get_user_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户学习统计数据"""
    # 单词统计 - 使用 UserWordRecord
    total_words = db.query(func.count(UserWordRecord.id)).filter(
        UserWordRecord.user_id == current_user.id
    ).scalar() or 0
    
    # 已掌握：复习次数>=5且连续正确
    mastered_words = db.query(func.count(UserWordRecord.id)).filter(
        UserWordRecord.user_id == current_user.id,
        UserWordRecord.repetitions >= 5
    ).scalar() or 0
    
    # 学习中：有记录但未掌握
    learning_words = db.query(func.count(UserWordRecord.id)).filter(
        UserWordRecord.user_id == current_user.id,
        UserWordRecord.repetitions > 0,
        UserWordRecord.repetitions < 5
    ).scalar() or 0
    
    # 笔记统计
    total_notes = db.query(func.count(Note.id)).filter(
        Note.user_id == current_user.id
    ).scalar() or 0
    
    # 学习天数 - 使用 DailyTask
    total_study_days = db.query(func.count(func.distinct(DailyTask.date))).filter(
        DailyTask.user_id == current_user.id,
        DailyTask.is_checked_in == True
    ).scalar() or 0
    
    # 今日学习 - 使用 DailyTask
    today = date.today()
    today_task = db.query(DailyTask).filter(
        DailyTask.user_id == current_user.id,
        DailyTask.date == today
    ).first()
    
    words_today = today_task.completed_words if today_task else 0
    review_today = today_task.completed_review if today_task else 0
    
    # 正确率 - 基于 UserWordRecord
    total_reviews = db.query(func.sum(UserWordRecord.review_count)).filter(
        UserWordRecord.user_id == current_user.id
    ).scalar() or 0
    
    total_wrong = db.query(func.sum(UserWordRecord.wrong_count)).filter(
        UserWordRecord.user_id == current_user.id
    ).scalar() or 0
    
    accuracy_rate = 0.0
    if total_reviews > 0:
        accuracy_rate = round((total_reviews - total_wrong) / total_reviews * 100, 1)
    
    return UserStats(
        total_words=total_words,
        mastered_words=mastered_words,
        learning_words=learning_words,
        total_notes=total_notes,
        total_study_days=total_study_days,
        streak_days=current_user.streak_days,
        total_study_time=current_user.total_study_time,
        accuracy_rate=accuracy_rate,
        words_today=words_today,
        review_today=review_today
    )


@router.get("/me/study-calendar")
async def get_study_calendar(
    year: int = None,
    month: int = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取学习日历数据"""
    from datetime import datetime
    
    if not year:
        year = datetime.now().year
    if not month:
        month = datetime.now().month
    
    # 查询该月的学习记录 - 使用 DailyTask
    records = db.query(DailyTask).filter(
        DailyTask.user_id == current_user.id,
        func.extract('year', DailyTask.date) == year,
        func.extract('month', DailyTask.date) == month
    ).all()
    
    calendar_data = {}
    for record in records:
        date_str = record.date.isoformat()
        calendar_data[date_str] = {
            "duration": record.study_duration or 0,
            "words_learned": record.completed_words or 0,
            "words_reviewed": record.completed_review or 0,
            "is_checked_in": record.is_checked_in
        }
    
    return calendar_data
