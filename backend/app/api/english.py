"""
英语学习模块API - 听力、阅读、口语
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from typing import Optional, List
from pydantic import BaseModel
from datetime import datetime
import json

from app.core.database import get_db
from app.services.auth_service import get_current_user
from app.models.user import User
from app.models.learning import (
    ListeningMaterial, ReadingArticle, SpeakingScenario, 
    SpeakingSentence, UserPracticeRecord, UserWordNote
)

router = APIRouter()


# ==================== Pydantic 模型 ====================

class ListeningMaterialResponse(BaseModel):
    id: int
    title: str
    description: Optional[str]
    audio_url: Optional[str]
    audio_text: Optional[str]
    audio_translation: Optional[str]
    duration: int
    category: str
    difficulty: str
    exercise_type: str
    exercises: Optional[dict]
    play_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class ReadingArticleResponse(BaseModel):
    id: int
    title: str
    summary: Optional[str]
    content: str
    translation: Optional[str]
    category: str
    difficulty: str
    exercise_type: str
    questions: Optional[list]
    word_count: int
    read_time: int
    view_count: int
    cover_image: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


class SpeakingScenarioResponse(BaseModel):
    id: int
    name: str
    description: Optional[str]
    emoji: str
    category: str
    difficulty: str
    user_role: str
    ai_role: str
    dialogue_script: Optional[list]
    practice_count: int
    created_at: datetime

    class Config:
        from_attributes = True


class SpeakingSentenceResponse(BaseModel):
    id: int
    english: str
    chinese: Optional[str]
    audio_url: Optional[str]
    category: str
    difficulty: str
    practice_count: int

    class Config:
        from_attributes = True


class PracticeRecordCreate(BaseModel):
    practice_type: str  # listening, reading, speaking
    material_id: int
    score: int = 0
    correct_count: int = 0
    total_count: int = 0
    detail: Optional[dict] = None
    duration: int = 0


class PracticeRecordResponse(BaseModel):
    id: int
    user_id: int
    practice_type: str
    material_id: int
    score: int
    correct_count: int
    total_count: int
    detail: Optional[dict]
    duration: int
    is_bookmarked: bool
    created_at: datetime

    class Config:
        from_attributes = True


class WordNoteCreate(BaseModel):
    word: str
    phonetic: Optional[str] = None
    meaning: Optional[str] = None
    source_type: str = 'reading'
    source_id: Optional[int] = None


class WordNoteResponse(BaseModel):
    id: int
    word: str
    phonetic: Optional[str]
    meaning: Optional[str]
    source_type: str
    source_id: Optional[int]
    created_at: datetime

    class Config:
        from_attributes = True


class StatsResponse(BaseModel):
    total_listening: int
    total_reading: int
    total_speaking: int
    completed_listening: int
    completed_reading: int
    completed_speaking: int
    average_score: float
    total_duration: int  # 总练习时长（分钟）


# ==================== 听力学习 API ====================

@router.get("/listening/materials", response_model=List[ListeningMaterialResponse])
async def get_listening_materials(
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    exercise_type: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """获取听力材料列表（无需登录）"""
    query = db.query(ListeningMaterial).filter(ListeningMaterial.is_active == True)
    
    if category:
        query = query.filter(ListeningMaterial.category == category)
    if difficulty:
        query = query.filter(ListeningMaterial.difficulty == difficulty)
    if exercise_type:
        query = query.filter(ListeningMaterial.exercise_type == exercise_type)
    
    materials = query.order_by(desc(ListeningMaterial.created_at)).offset(skip).limit(limit).all()
    
    # 解析JSON字段
    result = []
    for m in materials:
        data = {
            "id": m.id,
            "title": m.title,
            "description": m.description,
            "audio_url": m.audio_url,
            "audio_text": m.audio_text,
            "audio_translation": m.audio_translation,
            "duration": m.duration,
            "category": m.category,
            "difficulty": m.difficulty,
            "exercise_type": m.exercise_type,
            "exercises": json.loads(m.exercises) if m.exercises else None,
            "play_count": m.play_count,
            "created_at": m.created_at
        }
        result.append(data)
    
    return result


@router.get("/listening/materials/{material_id}", response_model=ListeningMaterialResponse)
async def get_listening_material(
    material_id: int,
    db: Session = Depends(get_db)
):
    """获取单个听力材料详情（无需登录）"""
    material = db.query(ListeningMaterial).filter(
        ListeningMaterial.id == material_id,
        ListeningMaterial.is_active == True
    ).first()
    
    if not material:
        raise HTTPException(status_code=404, detail="听力材料不存在")
    
    # 增加播放次数
    material.play_count += 1
    db.commit()
    
    return {
        "id": material.id,
        "title": material.title,
        "description": material.description,
        "audio_url": material.audio_url,
        "audio_text": material.audio_text,
        "audio_translation": material.audio_translation,
        "duration": material.duration,
        "category": material.category,
        "difficulty": material.difficulty,
        "exercise_type": material.exercise_type,
        "exercises": json.loads(material.exercises) if material.exercises else None,
        "play_count": material.play_count,
        "created_at": material.created_at
    }


# ==================== 阅读学习 API ====================

@router.get("/reading/articles", response_model=List[ReadingArticleResponse])
async def get_reading_articles(
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    exercise_type: Optional[str] = None,
    keyword: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """获取阅读文章列表（无需登录）"""
    query = db.query(ReadingArticle).filter(ReadingArticle.is_active == True)
    
    if category:
        query = query.filter(ReadingArticle.category == category)
    if difficulty:
        query = query.filter(ReadingArticle.difficulty == difficulty)
    if exercise_type:
        query = query.filter(ReadingArticle.exercise_type == exercise_type)
    if keyword:
        query = query.filter(ReadingArticle.title.ilike(f"%{keyword}%"))
    
    articles = query.order_by(desc(ReadingArticle.created_at)).offset(skip).limit(limit).all()
    
    result = []
    for a in articles:
        data = {
            "id": a.id,
            "title": a.title,
            "summary": a.summary,
            "content": a.content,
            "translation": a.translation,
            "category": a.category,
            "difficulty": a.difficulty,
            "exercise_type": a.exercise_type,
            "questions": json.loads(a.questions) if a.questions else None,
            "word_count": a.word_count,
            "read_time": a.read_time,
            "view_count": a.view_count,
            "cover_image": a.cover_image,
            "created_at": a.created_at
        }
        result.append(data)
    
    return result


@router.get("/reading/articles/{article_id}", response_model=ReadingArticleResponse)
async def get_reading_article(
    article_id: int,
    db: Session = Depends(get_db)
):
    """获取单篇文章详情（无需登录）"""
    article = db.query(ReadingArticle).filter(
        ReadingArticle.id == article_id,
        ReadingArticle.is_active == True
    ).first()
    
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")
    
    # 增加阅读次数
    article.view_count += 1
    db.commit()
    
    return {
        "id": article.id,
        "title": article.title,
        "summary": article.summary,
        "content": article.content,
        "translation": article.translation,
        "category": article.category,
        "difficulty": article.difficulty,
        "exercise_type": article.exercise_type,
        "questions": json.loads(article.questions) if article.questions else None,
        "word_count": article.word_count,
        "read_time": article.read_time,
        "view_count": article.view_count,
        "cover_image": article.cover_image,
        "created_at": article.created_at
    }


# ==================== 口语学习 API ====================

@router.get("/speaking/scenarios", response_model=List[SpeakingScenarioResponse])
async def get_speaking_scenarios(
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """获取口语情景列表（无需登录）"""
    query = db.query(SpeakingScenario).filter(SpeakingScenario.is_active == True)
    
    if category:
        query = query.filter(SpeakingScenario.category == category)
    if difficulty:
        query = query.filter(SpeakingScenario.difficulty == difficulty)
    
    scenarios = query.order_by(desc(SpeakingScenario.created_at)).offset(skip).limit(limit).all()
    
    result = []
    for s in scenarios:
        data = {
            "id": s.id,
            "name": s.name,
            "description": s.description,
            "emoji": s.emoji,
            "category": s.category,
            "difficulty": s.difficulty,
            "user_role": s.user_role,
            "ai_role": s.ai_role,
            "dialogue_script": json.loads(s.dialogue_script) if s.dialogue_script else None,
            "practice_count": s.practice_count,
            "created_at": s.created_at
        }
        result.append(data)
    
    return result


@router.get("/speaking/scenarios/{scenario_id}", response_model=SpeakingScenarioResponse)
async def get_speaking_scenario(
    scenario_id: int,
    db: Session = Depends(get_db)
):
    """获取单个情景详情（无需登录）"""
    scenario = db.query(SpeakingScenario).filter(
        SpeakingScenario.id == scenario_id,
        SpeakingScenario.is_active == True
    ).first()
    
    if not scenario:
        raise HTTPException(status_code=404, detail="情景不存在")
    
    # 增加练习次数
    scenario.practice_count += 1
    db.commit()
    
    return {
        "id": scenario.id,
        "name": scenario.name,
        "description": scenario.description,
        "emoji": scenario.emoji,
        "category": scenario.category,
        "difficulty": scenario.difficulty,
        "user_role": scenario.user_role,
        "ai_role": scenario.ai_role,
        "dialogue_script": json.loads(scenario.dialogue_script) if scenario.dialogue_script else None,
        "practice_count": scenario.practice_count,
        "created_at": scenario.created_at
    }


@router.get("/speaking/sentences", response_model=List[SpeakingSentenceResponse])
async def get_speaking_sentences(
    category: Optional[str] = None,
    difficulty: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db)
):
    """获取跟读句子列表（无需登录）"""
    query = db.query(SpeakingSentence).filter(SpeakingSentence.is_active == True)
    
    if category:
        query = query.filter(SpeakingSentence.category == category)
    if difficulty:
        query = query.filter(SpeakingSentence.difficulty == difficulty)
    
    sentences = query.order_by(desc(SpeakingSentence.created_at)).offset(skip).limit(limit).all()
    
    return sentences


# ==================== 练习记录 API ====================

@router.post("/practice/record", response_model=PracticeRecordResponse)
async def create_practice_record(
    record: PracticeRecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """保存练习记录"""
    db_record = UserPracticeRecord(
        user_id=current_user.id,
        practice_type=record.practice_type,
        material_id=record.material_id,
        score=record.score,
        correct_count=record.correct_count,
        total_count=record.total_count,
        detail=json.dumps(record.detail) if record.detail else None,
        duration=record.duration
    )
    
    db.add(db_record)
    db.commit()
    db.refresh(db_record)
    
    return {
        "id": db_record.id,
        "user_id": db_record.user_id,
        "practice_type": db_record.practice_type,
        "material_id": db_record.material_id,
        "score": db_record.score,
        "correct_count": db_record.correct_count,
        "total_count": db_record.total_count,
        "detail": json.loads(db_record.detail) if db_record.detail else None,
        "duration": db_record.duration,
        "is_bookmarked": db_record.is_bookmarked,
        "created_at": db_record.created_at
    }


@router.get("/practice/records", response_model=List[PracticeRecordResponse])
async def get_practice_records(
    practice_type: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户练习记录"""
    query = db.query(UserPracticeRecord).filter(UserPracticeRecord.user_id == current_user.id)
    
    if practice_type:
        query = query.filter(UserPracticeRecord.practice_type == practice_type)
    
    records = query.order_by(desc(UserPracticeRecord.created_at)).offset(skip).limit(limit).all()
    
    result = []
    for r in records:
        data = {
            "id": r.id,
            "user_id": r.user_id,
            "practice_type": r.practice_type,
            "material_id": r.material_id,
            "score": r.score,
            "correct_count": r.correct_count,
            "total_count": r.total_count,
            "detail": json.loads(r.detail) if r.detail else None,
            "duration": r.duration,
            "is_bookmarked": r.is_bookmarked,
            "created_at": r.created_at
        }
        result.append(data)
    
    return result


@router.put("/practice/record/{record_id}/bookmark")
async def toggle_bookmark(
    record_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """切换收藏状态"""
    record = db.query(UserPracticeRecord).filter(
        UserPracticeRecord.id == record_id,
        UserPracticeRecord.user_id == current_user.id
    ).first()
    
    if not record:
        raise HTTPException(status_code=404, detail="记录不存在")
    
    record.is_bookmarked = not record.is_bookmarked
    db.commit()
    
    return {"success": True, "is_bookmarked": record.is_bookmarked}


# ==================== 生词本 API ====================

@router.post("/wordnote", response_model=WordNoteResponse)
async def add_word_note(
    word_note: WordNoteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """添加生词到生词本"""
    # 检查是否已存在
    existing = db.query(UserWordNote).filter(
        UserWordNote.user_id == current_user.id,
        UserWordNote.word == word_note.word
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="该单词已在生词本中")
    
    db_note = UserWordNote(
        user_id=current_user.id,
        word=word_note.word,
        phonetic=word_note.phonetic,
        meaning=word_note.meaning,
        source_type=word_note.source_type,
        source_id=word_note.source_id
    )
    
    db.add(db_note)
    db.commit()
    db.refresh(db_note)
    
    return db_note


@router.get("/wordnotes", response_model=List[WordNoteResponse])
async def get_word_notes(
    source_type: Optional[str] = None,
    skip: int = 0,
    limit: int = 50,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取生词本"""
    query = db.query(UserWordNote).filter(UserWordNote.user_id == current_user.id)
    
    if source_type:
        query = query.filter(UserWordNote.source_type == source_type)
    
    notes = query.order_by(desc(UserWordNote.created_at)).offset(skip).limit(limit).all()
    
    return notes


@router.delete("/wordnote/{note_id}")
async def delete_word_note(
    note_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除生词"""
    note = db.query(UserWordNote).filter(
        UserWordNote.id == note_id,
        UserWordNote.user_id == current_user.id
    ).first()
    
    if not note:
        raise HTTPException(status_code=404, detail="生词不存在")
    
    db.delete(note)
    db.commit()
    
    return {"success": True}


# ==================== 统计 API ====================

@router.get("/stats", response_model=StatsResponse)
async def get_english_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取英语学习统计"""
    # 总材料数
    total_listening = db.query(ListeningMaterial).filter(ListeningMaterial.is_active == True).count()
    total_reading = db.query(ReadingArticle).filter(ReadingArticle.is_active == True).count()
    total_speaking = db.query(SpeakingScenario).filter(SpeakingScenario.is_active == True).count()
    total_speaking += db.query(SpeakingSentence).filter(SpeakingSentence.is_active == True).count()
    
    # 用户完成数（去重）
    completed_listening = db.query(func.count(func.distinct(UserPracticeRecord.material_id))).filter(
        UserPracticeRecord.user_id == current_user.id,
        UserPracticeRecord.practice_type == 'listening'
    ).scalar() or 0
    
    completed_reading = db.query(func.count(func.distinct(UserPracticeRecord.material_id))).filter(
        UserPracticeRecord.user_id == current_user.id,
        UserPracticeRecord.practice_type == 'reading'
    ).scalar() or 0
    
    completed_speaking = db.query(func.count(func.distinct(UserPracticeRecord.material_id))).filter(
        UserPracticeRecord.user_id == current_user.id,
        UserPracticeRecord.practice_type == 'speaking'
    ).scalar() or 0
    
    # 平均分
    avg_score = db.query(func.avg(UserPracticeRecord.score)).filter(
        UserPracticeRecord.user_id == current_user.id
    ).scalar() or 0
    
    # 总练习时长
    total_duration = db.query(func.sum(UserPracticeRecord.duration)).filter(
        UserPracticeRecord.user_id == current_user.id
    ).scalar() or 0
    
    return {
        "total_listening": total_listening,
        "total_reading": total_reading,
        "total_speaking": total_speaking,
        "completed_listening": completed_listening,
        "completed_reading": completed_reading,
        "completed_speaking": completed_speaking,
        "average_score": round(float(avg_score), 1),
        "total_duration": total_duration // 60  # 转换为分钟
    }


# ==================== 语音评分 API ====================

# 导入语音评分服务
from app.services.speech_service import speech_service

class SpeechAssessmentRequest(BaseModel):
    """语音评分请求"""
    text: str  # 目标文本（用户应该读的内容）
    audio_base64: Optional[str] = None  # 音频base64数据（用于Azure真实评分）
    user_text: Optional[str] = None  # 用户实际说的文本（语音识别结果，用于模拟评分）


class SpeechAssessmentResponse(BaseModel):
    """语音评分响应"""
    overall_score: float  # 总分 0-100
    pronunciation_score: float  # 发音分数
    fluency_score: float  # 流利度分数
    completeness_score: float  # 完整度分数
    accuracy_score: float  # 准确度分数
    feedback: str  # 评分反馈
    word_scores: Optional[list] = None  # 每个单词的评分
    suggestions: list  # 改进建议
    mode: str = "simulation"  # 评分模式: "azure" 或 "simulation"


@router.post("/speaking/assess", response_model=SpeechAssessmentResponse)
async def assess_speech(
    request: SpeechAssessmentRequest,
    db: Session = Depends(get_db)
):
    """
    AI语音评分接口
    
    支持两种评分模式：
    1. Azure模式：提供audio_base64时，使用Azure语音服务进行真实发音评估
    2. 模拟模式：仅提供user_text时，使用文本相似度进行评分
    
    Azure模式需要配置AZURE_SPEECH_KEY和AZURE_SPEECH_REGION环境变量
    """
    # 使用语音评分服务
    result = speech_service.assess_pronunciation(
        reference_text=request.text,
        audio_base64=request.audio_base64,
        user_text=request.user_text
    )
    
    # 判断评分模式
    mode = "azure" if (request.audio_base64 and speech_service.is_configured) else "simulation"
    
    return SpeechAssessmentResponse(
        overall_score=result.overall_score,
        pronunciation_score=result.pronunciation_score,
        fluency_score=result.fluency_score,
        completeness_score=result.completeness_score,
        accuracy_score=result.accuracy_score,
        feedback=result.feedback,
        word_scores=result.word_scores,
        suggestions=result.suggestions,
        mode=mode
    )


@router.get("/speaking/assess/status")
async def get_assessment_status():
    """
    获取语音评分服务状态
    
    返回Azure语音服务是否已配置
    """
    return {
        "azure_configured": speech_service.is_configured,
        "region": speech_service.region if speech_service.is_configured else None,
        "mode": "azure" if speech_service.is_configured else "simulation",
        "message": "Azure语音服务已配置" if speech_service.is_configured else "使用模拟评分模式（如需真实评分，请配置AZURE_SPEECH_KEY）"
    }
