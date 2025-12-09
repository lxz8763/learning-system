"""
单词相关 API
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from datetime import date, datetime

from app.core.database import get_db
from app.services.auth_service import get_current_user
from app.models.user import User
from app.models.word import Word, UserWordRecord
from app.models.learning import DailyTask
from app.schemas.word import WordResponse, WordCreate, WordReviewRequest, WordReviewResponse
from app.algorithms.sm2 import SM2Algorithm

router = APIRouter()


def get_or_create_daily_task(user_id: int, db: Session) -> DailyTask:
    """获取或创建今日任务"""
    today = date.today()
    task = db.query(DailyTask).filter(
        DailyTask.user_id == user_id,
        DailyTask.date == today
    ).first()
    
    if not task:
        task = DailyTask(
            user_id=user_id,
            date=today,
            planned_words=20,
            planned_review=10
        )
        db.add(task)
        db.commit()
        db.refresh(task)
    
    return task


@router.get("/", response_model=List[WordResponse])
async def get_words(
    book_id: Optional[str] = None,
    difficulty: Optional[int] = None,
    search: Optional[str] = None,
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """获取单词列表"""
    query = db.query(Word)
    
    # 按词库筛选
    if book_id:
        query = query.filter(Word.book_id == book_id)
    
    # 按难度筛选
    if difficulty:
        query = query.filter(Word.difficulty == difficulty)
    
    # 搜索单词
    if search:
        query = query.filter(Word.word.ilike(f"%{search}%"))
    
    words = query.order_by(Word.word_rank).offset(skip).limit(limit).all()
    return words


@router.get("/books")
async def get_word_books(db: Session = Depends(get_db)):
    """获取所有词库列表"""
    books = db.query(
        Word.book_id,
        Word.book_name,
        func.count(Word.id).label('word_count')
    ).group_by(Word.book_id, Word.book_name).all()
    
    return [
        {
            "book_id": b.book_id,
            "book_name": b.book_name,
            "word_count": b.word_count
        }
        for b in books
    ]


@router.get("/random")
async def get_random_words(
    book_id: Optional[str] = None,
    count: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """随机获取单词（用于学习新词）"""
    query = db.query(Word)
    
    if book_id:
        query = query.filter(Word.book_id == book_id)
    
    # 使用 SQLite 的 RANDOM() 函数
    words = query.order_by(func.random()).limit(count).all()
    return words


@router.get("/today-review")
async def get_today_review_words(
    limit: int = Query(20, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取今日需要复习的单词"""
    # 查询今日需要复习的单词
    records = db.query(UserWordRecord).filter(
        UserWordRecord.user_id == current_user.id,
        UserWordRecord.next_review_date <= date.today()
    ).order_by(UserWordRecord.next_review_date).limit(limit).all()
    
    result = []
    for record in records:
        word = db.query(Word).filter(Word.id == record.word_id).first()
        if word:
            result.append({
                "word": {
                    "id": word.id,
                    "word": word.word,
                    "uk_phonetic": word.uk_phonetic,
                    "us_phonetic": word.us_phonetic,
                    "definition": word.definition,
                    "definition_cn": word.definition_cn,
                    "example_sentence": word.example_sentence,
                    "example_translation": word.example_translation,
                    "book_name": word.book_name,
                },
                "record": {
                    "id": record.id,
                    "repetitions": record.repetitions,
                    "ease_factor": record.ease_factor,
                    "interval": record.interval,
                    "next_review_date": str(record.next_review_date),
                    "review_count": record.review_count,
                    "wrong_count": record.wrong_count,
                }
            })
    
    return result


@router.get("/new-words")
async def get_new_words(
    book_id: str = Query(..., description="词库ID"),
    count: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户未学习过的新单词"""
    # 获取用户已学习的单词ID
    learned_word_ids = db.query(UserWordRecord.word_id).filter(
        UserWordRecord.user_id == current_user.id
    ).subquery()
    
    # 获取未学习的单词
    new_words = db.query(Word).filter(
        Word.book_id == book_id,
        ~Word.id.in_(learned_word_ids)
    ).order_by(Word.word_rank).limit(count).all()
    
    return new_words


@router.post("/learn")
async def learn_word(
    word_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """开始学习一个新单词"""
    # 检查单词是否存在
    word = db.query(Word).filter(Word.id == word_id).first()
    if not word:
        raise HTTPException(status_code=404, detail="单词不存在")
    
    # 检查是否已有学习记录
    existing = db.query(UserWordRecord).filter(
        UserWordRecord.user_id == current_user.id,
        UserWordRecord.word_id == word_id
    ).first()
    
    if existing:
        return {"message": "单词已在学习列表中", "record_id": existing.id}
    
    # 创建学习记录
    record = UserWordRecord(
        user_id=current_user.id,
        word_id=word_id,
        next_review_date=date.today()  # 今天就需要首次复习
    )
    db.add(record)
    
    # 更新今日任务的学习进度
    task = get_or_create_daily_task(current_user.id, db)
    task.completed_words += 1
    
    db.commit()
    db.refresh(record)
    
    return {"message": "成功添加到学习列表", "record_id": record.id}


@router.post("/review", response_model=WordReviewResponse)
async def review_word(
    review_data: WordReviewRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """复习单词并更新记忆状态"""
    # 获取或创建学习记录
    record = db.query(UserWordRecord).filter(
        UserWordRecord.user_id == current_user.id,
        UserWordRecord.word_id == review_data.word_id
    ).first()
    
    if not record:
        record = UserWordRecord(
            user_id=current_user.id,
            word_id=review_data.word_id
        )
        db.add(record)
    
    # 使用 SM2 算法更新
    sm2 = SM2Algorithm()
    new_interval, new_ef, new_reps = sm2.calculate(
        quality=review_data.quality,
        repetitions=record.repetitions,
        ease_factor=record.ease_factor,
        interval=record.interval
    )
    
    # 更新记录
    record.repetitions = new_reps
    record.ease_factor = new_ef
    record.interval = new_interval
    record.next_review_date = sm2.next_review_date(new_interval)
    record.review_count += 1
    record.last_reviewed_at = datetime.utcnow()
    
    # 如果回答错误，增加错误计数
    if review_data.quality < 3:
        record.wrong_count += 1
    
    # 更新今日任务的复习进度
    task = get_or_create_daily_task(current_user.id, db)
    task.completed_review += 1
    
    db.commit()
    
    return WordReviewResponse(
        success=True,
        next_review_date=record.next_review_date,
        interval=new_interval
    )


@router.get("/stats")
async def get_word_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户单词学习统计"""
    # 总学习单词数
    total_learned = db.query(UserWordRecord).filter(
        UserWordRecord.user_id == current_user.id
    ).count()
    
    # 今日需要复习的单词数
    today_review = db.query(UserWordRecord).filter(
        UserWordRecord.user_id == current_user.id,
        UserWordRecord.next_review_date <= date.today()
    ).count()
    
    # 已掌握的单词（间隔大于21天）
    mastered = db.query(UserWordRecord).filter(
        UserWordRecord.user_id == current_user.id,
        UserWordRecord.interval >= 21
    ).count()
    
    # 学习中的单词
    learning = total_learned - mastered
    
    # 总复习次数
    total_reviews = db.query(func.sum(UserWordRecord.review_count)).filter(
        UserWordRecord.user_id == current_user.id
    ).scalar() or 0
    
    return {
        "total_learned": total_learned,
        "today_review": today_review,
        "mastered": mastered,
        "learning": learning,
        "total_reviews": total_reviews
    }


@router.get("/{word_id}", response_model=WordResponse)
async def get_word(word_id: int, db: Session = Depends(get_db)):
    """获取单个单词详情"""
    word = db.query(Word).filter(Word.id == word_id).first()
    if not word:
        raise HTTPException(status_code=404, detail="单词不存在")
    return word
