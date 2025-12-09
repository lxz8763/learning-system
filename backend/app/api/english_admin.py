"""
英语学习管理后台 API
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func
from typing import Optional, List
from pydantic import BaseModel
import json

from app.core.database import get_db
from app.models.user import User
from app.models.learning import (
    ListeningMaterial, ReadingArticle,
    SpeakingScenario, SpeakingSentence, UserPracticeRecord
)
from app.services.auth_service import get_current_user


router = APIRouter(prefix="/api/admin/english", tags=["英语管理后台"])


# ==================== 权限检查 ====================

def admin_required(current_user: User = Depends(get_current_user)):
    """管理员权限检查"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="需要管理员权限")
    return current_user


# ==================== 通用模型 ====================

class StatusUpdate(BaseModel):
    is_active: bool


# ==================== 听力材料管理 ====================

class ListeningCreate(BaseModel):
    title: str
    description: Optional[str] = None
    audio_url: Optional[str] = None
    transcript: Optional[str] = None  # 音频原文
    translation: Optional[str] = None  # 中文翻译
    duration: int = 60
    category: str = "daily"
    level: str = "medium"
    is_active: bool = True
    questions: Optional[list] = None


class ListeningUpdate(ListeningCreate):
    pass


@router.get("/listening")
async def get_listening_list(
    skip: int = 0,
    limit: int = 10,
    search: Optional[str] = None,
    level: Optional[str] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    """获取听力材料列表"""
    query = db.query(ListeningMaterial)
    
    if search:
        query = query.filter(ListeningMaterial.title.contains(search))
    if level:
        query = query.filter(ListeningMaterial.difficulty == level)
    if category:
        query = query.filter(ListeningMaterial.category == category)
    
    total = query.count()
    active_count = db.query(ListeningMaterial).filter(ListeningMaterial.is_active == True).count()
    total_duration = db.query(func.sum(ListeningMaterial.duration)).scalar() or 0
    
    items = query.order_by(ListeningMaterial.id.desc()).offset(skip).limit(limit).all()
    
    # 转换为前端期望的格式
    result_items = []
    for item in items:
        questions = None
        if item.exercises:
            try:
                questions = json.loads(item.exercises)
            except:
                pass
        
        result_items.append({
            "id": item.id,
            "title": item.title,
            "description": item.description,
            "audio_url": item.audio_url,
            "transcript": item.audio_text,
            "translation": item.audio_translation,
            "duration": item.duration,
            "category": item.category,
            "level": item.difficulty,
            "is_active": item.is_active,
            "questions": questions
        })
    
    return {
        "items": result_items,
        "total": total,
        "active_count": active_count,
        "total_duration": total_duration
    }


@router.post("/listening")
async def create_listening(
    data: ListeningCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    """创建听力材料"""
    exercises = json.dumps(data.questions) if data.questions else None
    
    material = ListeningMaterial(
        title=data.title,
        description=data.description,
        audio_url=data.audio_url,
        audio_text=data.transcript,
        audio_translation=data.translation,
        duration=data.duration,
        category=data.category,
        difficulty=data.level,
        exercises=exercises,
        is_active=data.is_active
    )
    db.add(material)
    db.commit()
    db.refresh(material)
    return {"id": material.id, "message": "创建成功"}


@router.put("/listening/{material_id}")
async def update_listening(
    material_id: int,
    data: ListeningUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    """更新听力材料"""
    material = db.query(ListeningMaterial).filter(ListeningMaterial.id == material_id).first()
    if not material:
        raise HTTPException(status_code=404, detail="材料不存在")
    
    material.title = data.title
    material.description = data.description
    material.audio_url = data.audio_url
    material.audio_text = data.transcript
    material.audio_translation = data.translation
    material.duration = data.duration
    material.category = data.category
    material.difficulty = data.level
    material.exercises = json.dumps(data.questions) if data.questions else None
    material.is_active = data.is_active
    
    db.commit()
    return {"message": "更新成功"}


@router.patch("/listening/{material_id}/status")
async def update_listening_status(
    material_id: int,
    data: StatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    """更新听力材料状态"""
    material = db.query(ListeningMaterial).filter(ListeningMaterial.id == material_id).first()
    if not material:
        raise HTTPException(status_code=404, detail="材料不存在")
    
    material.is_active = data.is_active
    db.commit()
    return {"success": True}


@router.delete("/listening/{material_id}")
async def delete_listening(
    material_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    """删除听力材料"""
    material = db.query(ListeningMaterial).filter(ListeningMaterial.id == material_id).first()
    if not material:
        raise HTTPException(status_code=404, detail="材料不存在")
    
    db.delete(material)
    db.commit()
    return {"success": True}


# ==================== 阅读材料管理 ====================

class ReadingCreate(BaseModel):
    title: str
    content: str
    translation: Optional[str] = None
    category: str = "technology"
    level: str = "medium"
    word_count: Optional[int] = None
    is_active: bool = True
    questions: Optional[list] = None


class ReadingUpdate(ReadingCreate):
    pass


@router.get("/reading")
async def get_reading_list(
    skip: int = 0,
    limit: int = 10,
    search: Optional[str] = None,
    level: Optional[str] = None,
    category: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    """获取阅读材料列表"""
    query = db.query(ReadingArticle)
    
    if search:
        query = query.filter(ReadingArticle.title.contains(search))
    if level:
        query = query.filter(ReadingArticle.difficulty == level)
    if category:
        query = query.filter(ReadingArticle.category == category)
    
    total = query.count()
    active_count = db.query(ReadingArticle).filter(ReadingArticle.is_active == True).count()
    total_words = db.query(func.sum(ReadingArticle.word_count)).scalar() or 0
    
    items = query.order_by(ReadingArticle.id.desc()).offset(skip).limit(limit).all()
    
    # 转换为前端期望的格式
    result_items = []
    for item in items:
        questions = None
        if item.questions:
            try:
                questions = json.loads(item.questions)
            except:
                pass
        
        result_items.append({
            "id": item.id,
            "title": item.title,
            "content": item.content,
            "translation": item.translation,
            "category": item.category,
            "level": item.difficulty,
            "word_count": item.word_count,
            "is_active": item.is_active,
            "questions": questions
        })
    
    return {
        "items": result_items,
        "total": total,
        "active_count": active_count,
        "total_words": total_words
    }


@router.post("/reading")
async def create_reading(
    data: ReadingCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    """创建阅读材料"""
    # 自动计算字数
    word_count = data.word_count or len(data.content.split())
    questions = json.dumps(data.questions) if data.questions else None
    
    article = ReadingArticle(
        title=data.title,
        content=data.content,
        translation=data.translation,
        category=data.category,
        difficulty=data.level,
        questions=questions,
        word_count=word_count,
        is_active=data.is_active
    )
    db.add(article)
    db.commit()
    db.refresh(article)
    return {"id": article.id, "message": "创建成功"}


@router.put("/reading/{article_id}")
async def update_reading(
    article_id: int,
    data: ReadingUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    """更新阅读材料"""
    article = db.query(ReadingArticle).filter(ReadingArticle.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")
    
    article.title = data.title
    article.content = data.content
    article.translation = data.translation
    article.category = data.category
    article.difficulty = data.level
    article.questions = json.dumps(data.questions) if data.questions else None
    article.word_count = data.word_count or len(data.content.split())
    article.is_active = data.is_active
    
    db.commit()
    return {"message": "更新成功"}


@router.patch("/reading/{article_id}/status")
async def update_reading_status(
    article_id: int,
    data: StatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    """更新阅读材料状态"""
    article = db.query(ReadingArticle).filter(ReadingArticle.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")
    
    article.is_active = data.is_active
    db.commit()
    return {"success": True}


@router.delete("/reading/{article_id}")
async def delete_reading(
    article_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    """删除阅读材料"""
    article = db.query(ReadingArticle).filter(ReadingArticle.id == article_id).first()
    if not article:
        raise HTTPException(status_code=404, detail="文章不存在")
    
    db.delete(article)
    db.commit()
    return {"success": True}


# ==================== 口语场景管理 ====================

class ScenarioCreate(BaseModel):
    name: str
    description: Optional[str] = None
    icon: str = "💬"
    level: str = "medium"
    is_active: bool = True


class ScenarioUpdate(ScenarioCreate):
    pass


@router.get("/speaking/scenarios")
async def get_scenario_list(
    skip: int = 0,
    limit: int = 10,
    search: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    """获取口语场景列表"""
    query = db.query(SpeakingScenario)
    
    if search:
        query = query.filter(SpeakingScenario.name.contains(search))
    
    total = query.count()
    items = query.order_by(SpeakingScenario.id.desc()).offset(skip).limit(limit).all()
    
    # 转换为前端期望的格式
    result_items = []
    for item in items:
        sentence_count = db.query(SpeakingSentence).filter(
            SpeakingSentence.category == item.category
        ).count()
        
        result_items.append({
            "id": item.id,
            "name": item.name,
            "icon": item.emoji,
            "description": item.description,
            "level": item.difficulty,
            "is_active": item.is_active,
            "sentence_count": sentence_count
        })
    
    return {
        "items": result_items,
        "total": total
    }


@router.post("/speaking/scenarios")
async def create_scenario(
    data: ScenarioCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    """创建口语场景"""
    scenario = SpeakingScenario(
        name=data.name,
        description=data.description,
        emoji=data.icon,
        difficulty=data.level,
        is_active=data.is_active
    )
    db.add(scenario)
    db.commit()
    db.refresh(scenario)
    return {"id": scenario.id, "message": "创建成功"}


@router.put("/speaking/scenarios/{scenario_id}")
async def update_scenario(
    scenario_id: int,
    data: ScenarioUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    """更新口语场景"""
    scenario = db.query(SpeakingScenario).filter(SpeakingScenario.id == scenario_id).first()
    if not scenario:
        raise HTTPException(status_code=404, detail="场景不存在")
    
    scenario.name = data.name
    scenario.description = data.description
    scenario.emoji = data.icon
    scenario.difficulty = data.level
    scenario.is_active = data.is_active
    
    db.commit()
    return {"message": "更新成功"}


@router.patch("/speaking/scenarios/{scenario_id}/status")
async def update_scenario_status(
    scenario_id: int,
    data: StatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    """更新口语场景状态"""
    scenario = db.query(SpeakingScenario).filter(SpeakingScenario.id == scenario_id).first()
    if not scenario:
        raise HTTPException(status_code=404, detail="场景不存在")
    
    scenario.is_active = data.is_active
    db.commit()
    return {"success": True}


@router.delete("/speaking/scenarios/{scenario_id}")
async def delete_scenario(
    scenario_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    """删除口语场景"""
    scenario = db.query(SpeakingScenario).filter(SpeakingScenario.id == scenario_id).first()
    if not scenario:
        raise HTTPException(status_code=404, detail="场景不存在")
    
    db.delete(scenario)
    db.commit()
    return {"success": True}


# ==================== 口语句子管理 ====================

class SentenceCreate(BaseModel):
    scenario_id: Optional[int] = None
    english_text: str
    chinese_text: Optional[str] = None
    audio_url: Optional[str] = None
    level: str = "medium"
    is_active: bool = True


class SentenceUpdate(SentenceCreate):
    pass


@router.get("/speaking/sentences")
async def get_sentence_list(
    skip: int = 0,
    limit: int = 10,
    scenario_id: Optional[int] = None,
    level: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    """获取口语句子列表"""
    query = db.query(SpeakingSentence)
    
    if level:
        query = query.filter(SpeakingSentence.difficulty == level)
    
    # 如果有scenario_id筛选
    if scenario_id:
        scenario = db.query(SpeakingScenario).filter(SpeakingScenario.id == scenario_id).first()
        if scenario:
            query = query.filter(SpeakingSentence.category == scenario.category)
    
    total = query.count()
    items = query.order_by(SpeakingSentence.id.desc()).offset(skip).limit(limit).all()
    
    # 转换为前端期望的格式
    result_items = []
    for item in items:
        result_items.append({
            "id": item.id,
            "scenario_id": None,
            "scenario_name": item.category,
            "english_text": item.english,
            "chinese_text": item.chinese,
            "audio_url": item.audio_url,
            "level": item.difficulty,
            "is_active": item.is_active
        })
    
    return {
        "items": result_items,
        "total": total
    }


@router.post("/speaking/sentences")
async def create_sentence(
    data: SentenceCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    """创建口语句子"""
    # 确定category
    category = "daily"
    if data.scenario_id:
        scenario = db.query(SpeakingScenario).filter(SpeakingScenario.id == data.scenario_id).first()
        if scenario:
            category = scenario.category
    
    sentence = SpeakingSentence(
        english=data.english_text,
        chinese=data.chinese_text,
        audio_url=data.audio_url,
        category=category,
        difficulty=data.level,
        is_active=data.is_active
    )
    db.add(sentence)
    db.commit()
    db.refresh(sentence)
    return {"id": sentence.id, "message": "创建成功"}


@router.put("/speaking/sentences/{sentence_id}")
async def update_sentence(
    sentence_id: int,
    data: SentenceUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    """更新口语句子"""
    sentence = db.query(SpeakingSentence).filter(SpeakingSentence.id == sentence_id).first()
    if not sentence:
        raise HTTPException(status_code=404, detail="句子不存在")
    
    sentence.english = data.english_text
    sentence.chinese = data.chinese_text
    sentence.audio_url = data.audio_url
    sentence.difficulty = data.level
    sentence.is_active = data.is_active
    
    db.commit()
    return {"message": "更新成功"}


@router.patch("/speaking/sentences/{sentence_id}/status")
async def update_sentence_status(
    sentence_id: int,
    data: StatusUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    """更新口语句子状态"""
    sentence = db.query(SpeakingSentence).filter(SpeakingSentence.id == sentence_id).first()
    if not sentence:
        raise HTTPException(status_code=404, detail="句子不存在")
    
    sentence.is_active = data.is_active
    db.commit()
    return {"success": True}


@router.delete("/speaking/sentences/{sentence_id}")
async def delete_sentence(
    sentence_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(admin_required)
):
    """删除口语句子"""
    sentence = db.query(SpeakingSentence).filter(SpeakingSentence.id == sentence_id).first()
    if not sentence:
        raise HTTPException(status_code=404, detail="句子不存在")
    
    db.delete(sentence)
    db.commit()
    return {"success": True}
