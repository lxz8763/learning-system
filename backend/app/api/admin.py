"""管理员API路由"""
from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File, Form
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, distinct
from typing import Optional
from datetime import datetime, timedelta
from passlib.context import CryptContext
import csv
import io

from ..core.database import get_db
from ..models.user import User
from ..models.learning import Note
from ..models.word import Word, UserWordRecord
from ..services.auth_service import get_current_user

router = APIRouter(prefix="/admin", tags=["admin"])
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


def require_admin(current_user: User = Depends(get_current_user)):
    """检查是否为管理员"""
    if not current_user.is_admin:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="需要管理员权限"
        )
    return current_user


# ============ 统计相关 ============

@router.get("/stats/dashboard")
async def get_dashboard_stats(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """获取仪表盘统计数据"""
    # 用户统计
    total_users = db.query(func.count(User.id)).scalar() or 0
    today = datetime.now().date()
    week_ago = today - timedelta(days=7)
    
    new_users_week = db.query(func.count(User.id)).filter(
        func.date(User.created_at) >= week_ago
    ).scalar() or 0
    
    # 单词统计
    total_words = db.query(func.count(Word.id)).scalar() or 0
    
    # 笔记统计
    total_notes = db.query(func.count(Note.id)).scalar() or 0
    
    # 今日学习统计
    today_learned = db.query(func.count(UserWordRecord.id)).filter(
        func.date(UserWordRecord.last_reviewed_at) == today
    ).scalar() or 0
    
    return {
        "totalUsers": total_users,
        "userGrowth": round(new_users_week / max(total_users - new_users_week, 1) * 100, 1),
        "totalWords": total_words,
        "wordGrowth": 5.2,
        "totalNotes": total_notes,
        "noteGrowth": 8.5,
        "todayStudyTime": today_learned * 2,  # 估算学习时长
        "studyTimeGrowth": 12.0
    }


@router.get("/stats/user-growth")
async def get_user_growth(
    days: int = 7,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """获取用户增长数据"""
    result = []
    today = datetime.now().date()
    
    for i in range(days - 1, -1, -1):
        date = today - timedelta(days=i)
        count = db.query(func.count(User.id)).filter(
            func.date(User.created_at) == date
        ).scalar() or 0
        result.append({
            "date": date.strftime("%m-%d"),
            "count": count
        })
    
    return result


@router.get("/stats/activities")
async def get_recent_activities(
    limit: int = 10,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """获取最近活动"""
    activities = []
    
    # 最近注册的用户
    recent_users = db.query(User).order_by(desc(User.created_at)).limit(5).all()
    for user in recent_users:
        activities.append({
            "type": "user",
            "content": f"新用户 {user.username} 注册",
            "time": user.created_at.isoformat() if user.created_at else None
        })
    
    # 最近创建的笔记
    recent_notes = db.query(Note).order_by(desc(Note.created_at)).limit(5).all()
    for note in recent_notes:
        user = db.query(User).filter(User.id == note.user_id).first()
        activities.append({
            "type": "note",
            "content": f"{user.username if user else '用户'} 创建了笔记 《{note.title}》",
            "time": note.created_at.isoformat() if note.created_at else None
        })
    
    # 按时间排序
    activities.sort(key=lambda x: x["time"] or "", reverse=True)
    
    return activities[:limit]


@router.get("/stats/learning")
async def get_learning_stats(
    days: int = 7,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """获取学习数据统计"""
    today = datetime.now().date()
    result = []
    
    for i in range(days - 1, -1, -1):
        date = today - timedelta(days=i)
        
        # 当天学习的用户数
        active_users = db.query(func.count(distinct(UserWordRecord.user_id))).filter(
            func.date(UserWordRecord.last_reviewed_at) == date
        ).scalar() or 0
        
        # 当天学习的单词数
        words_learned = db.query(func.count(UserWordRecord.id)).filter(
            func.date(UserWordRecord.last_reviewed_at) == date
        ).scalar() or 0
        
        # 当天创建的笔记数
        notes_created = db.query(func.count(Note.id)).filter(
            func.date(Note.created_at) == date
        ).scalar() or 0
        
        result.append({
            "date": date.strftime("%m-%d"),
            "activeUsers": active_users,
            "wordsLearned": words_learned,
            "notesCreated": notes_created
        })
    
    return result


@router.get("/stats/wordbook-usage")
async def get_wordbook_usage(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """获取词库使用统计"""
    # 从 Word 表中获取所有不同的词库
    wordbooks = db.query(
        Word.book_id,
        Word.book_name,
        func.count(Word.id).label('word_count')
    ).filter(Word.book_id.isnot(None)).group_by(Word.book_id, Word.book_name).all()
    
    result = []
    for wb in wordbooks:
        book_id = wb.book_id
        book_name = wb.book_name or book_id
        word_count = wb.word_count
        
        # 学习该词库的用户数
        user_count = db.query(func.count(distinct(UserWordRecord.user_id))).join(
            Word, UserWordRecord.word_id == Word.id
        ).filter(Word.book_id == book_id).scalar() or 0
        
        # 该词库被学习的单词数（去重）
        learned_count = db.query(func.count(distinct(UserWordRecord.word_id))).join(
            Word, UserWordRecord.word_id == Word.id
        ).filter(Word.book_id == book_id).scalar() or 0
        
        result.append({
            "id": book_id,
            "name": book_name,
            "wordCount": word_count,
            "userCount": user_count,
            "learnedCount": learned_count,
            "learnRate": round(learned_count / max(word_count, 1) * 100, 1)
        })
    
    # 按用户数排序
    result.sort(key=lambda x: x["userCount"], reverse=True)
    return result


@router.get("/stats/hot-words")
async def get_hot_words(
    limit: int = 20,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """获取热门词汇（学习次数最多的单词）"""
    # 统计每个单词被学习的次数
    hot_words = db.query(
        Word.id,
        Word.word,
        Word.definition_cn,
        func.count(UserWordRecord.id).label('learn_count')
    ).join(
        UserWordRecord, UserWordRecord.word_id == Word.id
    ).group_by(Word.id).order_by(desc('learn_count')).limit(limit).all()
    
    result = []
    for word in hot_words:
        result.append({
            "id": word.id,
            "word": word.word,
            "definition": word.definition_cn,
            "learnCount": word.learn_count
        })
    
    return result


@router.get("/stats/learning-ranking")
async def get_learning_ranking(
    days: int = 7,
    limit: int = 10,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """获取学习排行榜"""
    since_date = datetime.now().date() - timedelta(days=days)
    
    # 统计每个用户的学习单词数
    rankings = db.query(
        User.id,
        User.username,
        User.avatar,
        func.count(UserWordRecord.id).label('word_count')
    ).join(
        UserWordRecord, UserWordRecord.user_id == User.id
    ).filter(
        func.date(UserWordRecord.last_reviewed_at) >= since_date
    ).group_by(User.id).order_by(desc('word_count')).limit(limit).all()
    
    result = []
    for i, r in enumerate(rankings):
        result.append({
            "rank": i + 1,
            "userId": r.id,
            "username": r.username,
            "avatar": r.avatar,
            "wordCount": r.word_count
        })
    
    return result


@router.get("/stats/overview")
async def get_stats_overview(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """获取综合数据概览"""
    today = datetime.now().date()
    yesterday = today - timedelta(days=1)
    week_ago = today - timedelta(days=7)
    month_ago = today - timedelta(days=30)
    
    # 用户统计
    total_users = db.query(func.count(User.id)).scalar() or 0
    new_users_today = db.query(func.count(User.id)).filter(
        func.date(User.created_at) == today
    ).scalar() or 0
    new_users_yesterday = db.query(func.count(User.id)).filter(
        func.date(User.created_at) == yesterday
    ).scalar() or 0
    active_users_week = db.query(func.count(distinct(UserWordRecord.user_id))).filter(
        func.date(UserWordRecord.last_reviewed_at) >= week_ago
    ).scalar() or 0
    
    # 词库统计（从 Word 表统计不同的 book_id）
    total_wordbooks = db.query(func.count(distinct(Word.book_id))).filter(Word.book_id.isnot(None)).scalar() or 0
    total_words = db.query(func.count(Word.id)).scalar() or 0
    
    # 笔记统计
    total_notes = db.query(func.count(Note.id)).scalar() or 0
    notes_today = db.query(func.count(Note.id)).filter(
        func.date(Note.created_at) == today
    ).scalar() or 0
    notes_yesterday = db.query(func.count(Note.id)).filter(
        func.date(Note.created_at) == yesterday
    ).scalar() or 0
    
    # 学习统计
    total_records = db.query(func.count(UserWordRecord.id)).scalar() or 0
    records_today = db.query(func.count(UserWordRecord.id)).filter(
        func.date(UserWordRecord.last_reviewed_at) == today
    ).scalar() or 0
    records_yesterday = db.query(func.count(UserWordRecord.id)).filter(
        func.date(UserWordRecord.last_reviewed_at) == yesterday
    ).scalar() or 0
    
    return {
        "users": {
            "total": total_users,
            "today": new_users_today,
            "yesterday": new_users_yesterday,
            "activeWeek": active_users_week,
            "trend": new_users_today - new_users_yesterday
        },
        "wordbooks": {
            "total": total_wordbooks,
            "totalWords": total_words
        },
        "notes": {
            "total": total_notes,
            "today": notes_today,
            "yesterday": notes_yesterday,
            "trend": notes_today - notes_yesterday
        },
        "learning": {
            "totalRecords": total_records,
            "today": records_today,
            "yesterday": records_yesterday,
            "trend": records_today - records_yesterday
        }
    }


# ============ 用户管理 ============

@router.get("/users")
async def get_users(
    page: int = Query(1, ge=1),
    pageSize: int = Query(10, ge=1, le=100),
    search: Optional[str] = None,
    role: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """获取用户列表"""
    query = db.query(User)
    
    # 搜索
    if search:
        query = query.filter(
            (User.username.contains(search)) | 
            (User.email.contains(search))
        )
    
    # 角色筛选
    if role == "admin":
        query = query.filter(User.is_admin == True)
    elif role == "user":
        query = query.filter(User.is_admin == False)
    
    # 状态筛选
    if status == "active":
        query = query.filter(User.is_active == True)
    elif status == "disabled":
        query = query.filter(User.is_active == False)
    
    # 分页
    total = query.count()
    users = query.order_by(desc(User.created_at)).offset((page - 1) * pageSize).limit(pageSize).all()
    
    return {
        "users": [
            {
                "id": u.id,
                "username": u.username,
                "email": u.email,
                "avatar": u.avatar,
                "is_admin": u.is_admin,
                "is_active": u.is_active,
                "created_at": u.created_at.isoformat() if u.created_at else None,
                "last_login": u.last_login.isoformat() if u.last_login else None,
                "gender": u.gender,
                "phone": u.phone,
                "school": u.school,
                "major": u.major,
                "grade": u.grade
            }
            for u in users
        ],
        "total": total
    }


@router.get("/users/export")
async def export_users(
    search: Optional[str] = None,
    role: Optional[str] = None,
    status: Optional[str] = None,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """导出用户数据为CSV格式"""
    query = db.query(User)
    
    # 搜索筛选
    if search:
        query = query.filter(
            (User.username.contains(search)) | 
            (User.email.contains(search))
        )
    
    # 角色筛选
    if role == "admin":
        query = query.filter(User.is_admin == True)
    elif role == "user":
        query = query.filter(User.is_admin == False)
    
    # 状态筛选
    if status == "active":
        query = query.filter(User.is_active == True)
    elif status == "disabled":
        query = query.filter(User.is_active == False)
    
    users = query.order_by(desc(User.created_at)).all()
    
    if not users:
        raise HTTPException(status_code=404, detail="没有符合条件的用户数据")
    
    # 统计每个用户的笔记数和单词数
    user_stats = {}
    for user in users:
        note_count = db.query(func.count(Note.id)).filter(Note.user_id == user.id).scalar() or 0
        word_count = db.query(func.count(UserWordRecord.id)).filter(UserWordRecord.user_id == user.id).scalar() or 0
        user_stats[user.id] = {"note_count": note_count, "word_count": word_count}
    
    # 生成CSV内容
    output = io.StringIO()
    writer = csv.writer(output)
    
    # 写入BOM以支持Excel正确显示中文
    output.write('\ufeff')
    
    # 写入表头
    writer.writerow([
        'ID', '用户名', '邮箱', '手机号', '性别', '学校', '专业', '年级',
        '角色', '状态', '注册时间', '最后登录', '笔记数', '学习单词数', '个人简介'
    ])
    
    # 写入数据
    for user in users:
        stats = user_stats.get(user.id, {"note_count": 0, "word_count": 0})
        writer.writerow([
            user.id,
            user.username,
            user.email or '',
            user.phone or '',
            {'male': '男', 'female': '女'}.get(user.gender, '未设置'),
            user.school or '',
            user.major or '',
            user.grade or '',
            '管理员' if user.is_admin else '普通用户',
            '正常' if user.is_active else '已禁用',
            user.created_at.strftime('%Y-%m-%d %H:%M:%S') if user.created_at else '',
            user.last_login.strftime('%Y-%m-%d %H:%M:%S') if user.last_login else '从未登录',
            stats["note_count"],
            stats["word_count"],
            user.bio or ''
        ])
    
    output.seek(0)
    filename = f"users_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv; charset=utf-8",
        headers={"Content-Disposition": f"attachment; filename={filename}"}
    )


@router.get("/users/{user_id}")
async def get_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """获取单个用户详情"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    # 统计信息
    note_count = db.query(func.count(Note.id)).filter(Note.user_id == user_id).scalar() or 0
    word_count = db.query(func.count(UserWordRecord.id)).filter(UserWordRecord.user_id == user_id).scalar() or 0
    
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "avatar": user.avatar,
        "is_admin": user.is_admin,
        "is_active": user.is_active,
        "created_at": user.created_at.isoformat() if user.created_at else None,
        "last_login": user.last_login.isoformat() if user.last_login else None,
        "gender": user.gender,
        "birthday": user.birthday.isoformat() if user.birthday else None,
        "phone": user.phone,
        "school": user.school,
        "major": user.major,
        "grade": user.grade,
        "bio": user.bio,
        "study_goal": user.study_goal,
        "target_school": user.target_school,
        "stats": {
            "noteCount": note_count,
            "wordCount": word_count
        }
    }


@router.post("/users/{user_id}/toggle-active")
async def toggle_user_active(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """切换用户启用/禁用状态"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    if user.id == admin.id:
        raise HTTPException(status_code=400, detail="不能禁用自己的账号")
    
    user.is_active = not user.is_active
    db.commit()
    
    return {"success": True, "is_active": user.is_active}


@router.post("/users/{user_id}/toggle-admin")
async def toggle_user_admin(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """切换用户管理员权限"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    if user.id == admin.id:
        raise HTTPException(status_code=400, detail="不能修改自己的管理员权限")
    
    user.is_admin = not user.is_admin
    db.commit()
    
    return {"success": True, "is_admin": user.is_admin}


@router.post("/users/{user_id}/reset-password")
async def reset_user_password(
    user_id: int,
    data: dict,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """重置用户密码"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    new_password = data.get("new_password")
    if not new_password or len(new_password) < 6:
        raise HTTPException(status_code=400, detail="密码长度至少6位")
    
    user.hashed_password = pwd_context.hash(new_password)
    db.commit()
    
    return {"success": True}


@router.delete("/users/{user_id}")
async def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """删除用户"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    if user.id == admin.id:
        raise HTTPException(status_code=400, detail="不能删除自己的账号")
    
    # 删除用户相关数据
    db.query(Note).filter(Note.user_id == user_id).delete()
    db.query(UserWordRecord).filter(UserWordRecord.user_id == user_id).delete()
    db.delete(user)
    db.commit()
    
    return {"success": True}


# ============ 词库管理 ============

@router.get("/wordbooks")
async def get_wordbooks(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """获取词库列表"""
    # 从 Word 表中获取唯一的词库
    books_query = db.query(
        Word.book_id,
        Word.book_name,
        Word.tags,
        func.count(Word.id).label('word_count')
    ).group_by(Word.book_id, Word.book_name, Word.tags).all()
    
    result = []
    total_words = 0
    
    for book in books_query:
        if not book.book_id:
            continue
        user_count = db.query(func.count(func.distinct(UserWordRecord.user_id))).filter(
            UserWordRecord.word_id.in_(
                db.query(Word.id).filter(Word.book_id == book.book_id)
            )
        ).scalar() or 0
        
        total_words += book.word_count
        result.append({
            "book_id": book.book_id,
            "book_name": book.book_name or book.book_id,
            "word_count": book.word_count,
            "user_count": user_count,
            "tags": book.tags or ""
        })
    
    # 今日学习数
    today = datetime.now().date()
    learned_today = db.query(func.count(UserWordRecord.id)).filter(
        func.date(UserWordRecord.last_reviewed_at) == today
    ).scalar() or 0
    
    return {
        "books": result,
        "totalBooks": len(result),
        "totalWords": total_words,
        "learnedToday": learned_today
    }


@router.delete("/wordbooks/{book_id}")
async def delete_wordbook(
    book_id: str,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """删除词库"""
    # 检查词库是否存在
    word_count = db.query(func.count(Word.id)).filter(Word.book_id == book_id).scalar() or 0
    if word_count == 0:
        raise HTTPException(status_code=404, detail="词库不存在")
    
    # 删除相关单词和学习记录
    word_ids = [w.id for w in db.query(Word.id).filter(Word.book_id == book_id).all()]
    if word_ids:
        db.query(UserWordRecord).filter(UserWordRecord.word_id.in_(word_ids)).delete(synchronize_session=False)
    db.query(Word).filter(Word.book_id == book_id).delete()
    db.commit()
    
    return {"success": True}


@router.post("/wordbooks/import")
async def import_wordbook(
    file: UploadFile = File(...),
    book_id: str = Form(...),
    book_name: str = Form(...),
    tags: str = Form(""),
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """导入词库
    
    支持 CSV 和 Excel 格式
    CSV 格式要求：word,definition_cn,uk_phonetic,us_phonetic,example_sentence,example_translation
    """
    # 检查词库ID是否已存在
    existing = db.query(func.count(Word.id)).filter(Word.book_id == book_id).scalar() or 0
    if existing > 0:
        raise HTTPException(status_code=400, detail=f"词库ID '{book_id}' 已存在，请使用其他ID或先删除已有词库")
    
    # 读取文件内容
    content = await file.read()
    filename = file.filename.lower()
    
    words_to_add = []
    errors = []
    
    try:
        if filename.endswith('.csv'):
            # 解析 CSV 文件
            text_content = content.decode('utf-8-sig')  # 处理 BOM
            reader = csv.DictReader(io.StringIO(text_content))
            
            for idx, row in enumerate(reader, 1):
                word_text = row.get('word', '').strip()
                if not word_text:
                    errors.append(f"第 {idx} 行：单词为空，跳过")
                    continue
                
                words_to_add.append({
                    'word': word_text,
                    'definition_cn': row.get('definition_cn', row.get('translation', row.get('meaning', ''))).strip(),
                    'uk_phonetic': row.get('uk_phonetic', row.get('phonetic', '')).strip(),
                    'us_phonetic': row.get('us_phonetic', '').strip(),
                    'example_sentence': row.get('example_sentence', row.get('example', '')).strip(),
                    'example_translation': row.get('example_translation', '').strip(),
                    'difficulty': int(row.get('difficulty', 1)) if row.get('difficulty', '').isdigit() else 1
                })
                
        elif filename.endswith(('.xlsx', '.xls')):
            # 解析 Excel 文件
            try:
                import openpyxl
                from io import BytesIO
                
                wb = openpyxl.load_workbook(BytesIO(content), read_only=True)
                ws = wb.active
                
                # 获取表头
                headers = []
                for cell in ws[1]:
                    headers.append(str(cell.value).lower() if cell.value else '')
                
                # 映射列名
                col_map = {}
                for idx, h in enumerate(headers):
                    if h in ['word', '单词', 'english']:
                        col_map['word'] = idx
                    elif h in ['definition_cn', 'translation', 'meaning', '释义', '中文', '翻译']:
                        col_map['definition_cn'] = idx
                    elif h in ['uk_phonetic', 'phonetic', '音标', '英式音标']:
                        col_map['uk_phonetic'] = idx
                    elif h in ['us_phonetic', '美式音标']:
                        col_map['us_phonetic'] = idx
                    elif h in ['example_sentence', 'example', '例句']:
                        col_map['example_sentence'] = idx
                    elif h in ['example_translation', '例句翻译']:
                        col_map['example_translation'] = idx
                    elif h in ['difficulty', '难度']:
                        col_map['difficulty'] = idx
                
                if 'word' not in col_map:
                    raise HTTPException(status_code=400, detail="Excel文件必须包含 'word' 或 '单词' 列")
                
                # 读取数据行
                for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), 2):
                    word_text = str(row[col_map['word']]).strip() if row[col_map['word']] else ''
                    if not word_text:
                        continue
                    
                    words_to_add.append({
                        'word': word_text,
                        'definition_cn': str(row[col_map.get('definition_cn', 0)] or '').strip() if 'definition_cn' in col_map else '',
                        'uk_phonetic': str(row[col_map.get('uk_phonetic', 0)] or '').strip() if 'uk_phonetic' in col_map else '',
                        'us_phonetic': str(row[col_map.get('us_phonetic', 0)] or '').strip() if 'us_phonetic' in col_map else '',
                        'example_sentence': str(row[col_map.get('example_sentence', 0)] or '').strip() if 'example_sentence' in col_map else '',
                        'example_translation': str(row[col_map.get('example_translation', 0)] or '').strip() if 'example_translation' in col_map else '',
                        'difficulty': int(row[col_map.get('difficulty', 0)] or 1) if 'difficulty' in col_map else 1
                    })
                
                wb.close()
                
            except ImportError:
                raise HTTPException(status_code=500, detail="服务器未安装 openpyxl，无法处理 Excel 文件。请使用 CSV 格式或联系管理员安装依赖。")
        else:
            raise HTTPException(status_code=400, detail="不支持的文件格式，请上传 CSV 或 Excel (.xlsx) 文件")
        
        if not words_to_add:
            raise HTTPException(status_code=400, detail="文件中没有有效的单词数据")
        
        # 批量插入单词
        for idx, word_data in enumerate(words_to_add, 1):
            new_word = Word(
                word=word_data['word'],
                definition_cn=word_data['definition_cn'],
                uk_phonetic=word_data['uk_phonetic'],
                us_phonetic=word_data['us_phonetic'],
                example_sentence=word_data['example_sentence'],
                example_translation=word_data['example_translation'],
                difficulty=word_data['difficulty'],
                book_id=book_id,
                book_name=book_name,
                tags=tags,
                word_rank=idx
            )
            db.add(new_word)
        
        db.commit()
        
        return {
            "success": True,
            "message": f"成功导入 {len(words_to_add)} 个单词到词库 '{book_name}'",
            "count": len(words_to_add),
            "errors": errors[:10] if errors else []  # 最多返回10条错误信息
        }
        
    except HTTPException:
        raise
    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"导入失败: {str(e)}")


@router.get("/wordbooks/{book_id}/export")
async def export_wordbook(
    book_id: str,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """导出词库为CSV格式"""
    words = db.query(Word).filter(Word.book_id == book_id).order_by(Word.word_rank).all()
    
    if not words:
        raise HTTPException(status_code=404, detail="词库不存在或为空")
    
    # 生成CSV内容
    output = io.StringIO()
    writer = csv.writer(output)
    
    # 写入表头
    writer.writerow(['word', 'definition_cn', 'uk_phonetic', 'us_phonetic', 'example_sentence', 'example_translation', 'difficulty'])
    
    # 写入数据
    for word in words:
        writer.writerow([
            word.word,
            word.definition_cn or '',
            word.uk_phonetic or '',
            word.us_phonetic or '',
            word.example_sentence or '',
            word.example_translation or '',
            word.difficulty or 1
        ])
    
    output.seek(0)
    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f"attachment; filename={book_id}.csv"}
    )


# ============ 笔记管理 ============

@router.get("/notes")
async def get_notes(
    page: int = Query(1, ge=1),
    pageSize: int = Query(10, ge=1, le=100),
    search: Optional[str] = None,
    userId: Optional[int] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """获取笔记列表"""
    query = db.query(Note)
    
    # 搜索
    if search:
        query = query.filter(
            (Note.title.contains(search)) | 
            (Note.content.contains(search))
        )
    
    # 用户筛选
    if userId:
        query = query.filter(Note.user_id == userId)
    
    # 分类筛选
    if category:
        query = query.filter(Note.category == category)
    
    # 分页
    total = query.count()
    notes = query.order_by(desc(Note.created_at)).offset((page - 1) * pageSize).limit(pageSize).all()
    
    # 获取所有用户信息
    user_ids = list(set(n.user_id for n in notes))
    users_map = {u.id: u for u in db.query(User).filter(User.id.in_(user_ids)).all()}
    
    # 获取所有分类
    categories = db.query(func.distinct(Note.category)).filter(Note.category != None).all()
    categories = [c[0] for c in categories if c[0]]
    
    # 获取所有笔记作者
    all_users = db.query(User.id, User.username).filter(
        User.id.in_(db.query(func.distinct(Note.user_id)))
    ).all()
    
    return {
        "notes": [
            {
                "id": n.id,
                "title": n.title,
                "content": n.content[:200] if n.content else "",
                "category": n.category,
                "tags": n.tags.split(',') if n.tags else [],
                "is_pinned": n.is_starred,
                "username": users_map.get(n.user_id, {}).username if users_map.get(n.user_id) else "未知用户",
                "created_at": n.created_at.isoformat() if n.created_at else None
            }
            for n in notes
        ],
        "total": total,
        "users": [{"id": u[0], "username": u[1]} for u in all_users],
        "categories": categories
    }


@router.delete("/notes/{note_id}")
async def delete_note(
    note_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """删除笔记"""
    note = db.query(Note).filter(Note.id == note_id).first()
    if not note:
        raise HTTPException(status_code=404, detail="笔记不存在")
    
    db.delete(note)
    db.commit()
    
    return {"success": True}


# ============ 系统设置 ============

from ..models.settings import SystemSetting, DEFAULT_SETTINGS
import json


def get_setting_value(db: Session, key: str, default=None):
    """获取单个设置值"""
    setting = db.query(SystemSetting).filter(SystemSetting.key == key).first()
    if setting:
        return setting.value
    # 返回默认值
    if key in DEFAULT_SETTINGS:
        return DEFAULT_SETTINGS[key]["value"]
    return default


def set_setting_value(db: Session, key: str, value: str, category: str = "basic"):
    """设置单个值"""
    setting = db.query(SystemSetting).filter(SystemSetting.key == key).first()
    if setting:
        setting.value = value
    else:
        setting = SystemSetting(
            key=key,
            value=value,
            category=category,
            description=DEFAULT_SETTINGS.get(key, {}).get("description", "")
        )
        db.add(setting)
    db.commit()
    return setting


@router.get("/settings")
async def get_settings(
    category: Optional[str] = None,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """获取系统设置"""
    # 从数据库获取已保存的设置
    query = db.query(SystemSetting)
    if category:
        query = query.filter(SystemSetting.category == category)
    saved_settings = {s.key: s.value for s in query.all()}
    
    # 合并默认设置
    result = {}
    for key, config in DEFAULT_SETTINGS.items():
        if category and config["category"] != category:
            continue
        cat = config["category"]
        if cat not in result:
            result[cat] = {}
        
        value = saved_settings.get(key, config["value"])
        # 尝试解析JSON
        try:
            if value.startswith('[') or value.startswith('{'):
                value = json.loads(value)
            elif value == "true":
                value = True
            elif value == "false":
                value = False
            elif value.isdigit():
                value = int(value)
        except:
            pass
        
        result[cat][key] = value
    
    return result


@router.put("/settings")
async def update_settings(
    settings: dict,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """更新系统设置"""
    updated_keys = []
    
    for key, value in settings.items():
        # 确定分类
        category = "basic"
        if key in DEFAULT_SETTINGS:
            category = DEFAULT_SETTINGS[key]["category"]
        
        # 转换值为字符串
        if isinstance(value, bool):
            str_value = "true" if value else "false"
        elif isinstance(value, (list, dict)):
            str_value = json.dumps(value, ensure_ascii=False)
        else:
            str_value = str(value)
        
        set_setting_value(db, key, str_value, category)
        updated_keys.append(key)
    
    return {"success": True, "updated": updated_keys}


@router.get("/settings/{key}")
async def get_single_setting(
    key: str,
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """获取单个设置"""
    value = get_setting_value(db, key)
    if value is None:
        raise HTTPException(status_code=404, detail="设置项不存在")
    
    # 尝试解析
    try:
        if value.startswith('[') or value.startswith('{'):
            value = json.loads(value)
        elif value == "true":
            value = True
        elif value == "false":
            value = False
        elif value.isdigit():
            value = int(value)
    except:
        pass
    
    return {"key": key, "value": value}


@router.get("/system-info")
async def get_system_info(
    db: Session = Depends(get_db),
    admin: User = Depends(require_admin)
):
    """获取系统信息"""
    import platform
    import sys
    
    # 统计信息
    total_users = db.query(func.count(User.id)).scalar() or 0
    total_words = db.query(func.count(Word.id)).scalar() or 0
    total_notes = db.query(func.count(Note.id)).scalar() or 0
    
    return {
        "version": "1.0.0",
        "python_version": sys.version.split()[0],
        "platform": platform.system(),
        "database": "SQLite",
        "server_time": datetime.now().isoformat(),
        "stats": {
            "total_users": total_users,
            "total_words": total_words,
            "total_notes": total_notes
        }
    }
