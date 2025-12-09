"""
学习笔记 API
"""
import os
import httpx
from datetime import datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import or_, func

from app.core.database import get_db
from app.core.config import settings
from app.services.auth_service import get_current_user
from app.models.user import User
from app.models.learning import Note, NoteCategory, NoteTag, NoteTagRelation
from app.schemas.learning import (
    NoteCreate, NoteResponse, NoteUpdate, AIAssistRequest,
    NoteCategoryCreate, NoteCategoryUpdate, NoteCategoryResponse,
    NoteTagCreate, NoteTagUpdate, NoteTagResponse
)

router = APIRouter()


# ==================== 笔记 CRUD ====================

@router.get("/", response_model=List[NoteResponse])
async def get_notes(
    category: Optional[str] = None,
    search: Optional[str] = None,
    starred_only: bool = False,
    skip: int = 0,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取笔记列表"""
    query = db.query(Note).filter(Note.user_id == current_user.id)
    
    if category:
        query = query.filter(Note.category == category)
    
    if starred_only:
        query = query.filter(Note.is_starred == True)
    
    if search:
        search_pattern = f"%{search}%"
        query = query.filter(
            or_(
                Note.title.ilike(search_pattern),
                Note.content.ilike(search_pattern),
                Note.tags.ilike(search_pattern)
            )
        )
    
    notes = query.order_by(Note.updated_at.desc()).offset(skip).limit(limit).all()
    return notes


@router.get("/count")
async def get_note_count(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取笔记统计"""
    total = db.query(Note).filter(Note.user_id == current_user.id).count()
    starred = db.query(Note).filter(
        Note.user_id == current_user.id,
        Note.is_starred == True
    ).count()
    
    # 按分类统计
    categories = {}
    for cat in ['general', 'vocabulary', 'grammar', 'reading']:
        count = db.query(Note).filter(
            Note.user_id == current_user.id,
            Note.category == cat
        ).count()
        categories[cat] = count
    
    return {
        "total": total,
        "starred": starred,
        "categories": categories
    }


@router.post("/ai-assist")
async def ai_assist(
    request: AIAssistRequest,
    current_user: User = Depends(get_current_user)
):
    """AI助手功能 - 使用硅基流动 DeepSeek API"""
    
    # 从配置获取 API Key
    api_key = settings.SILICONFLOW_API_KEY
    
    if not api_key:
        # 如果没有配置API Key，返回模拟响应
        return get_mock_response(request)
    
    # 根据action构建不同的提示词
    prompts = {
        'explain': f"请详细解释以下内容，用通俗易懂的语言帮助学生理解：\n\n{request.content}",
        'summarize': f"请简洁地总结以下内容的要点：\n\n{request.content}",
        'expand': f"请对以下内容进行扩展，添加更多相关知识点和例子：\n\n{request.content}",
        'correct': f"请检查以下内容的语法和表达，指出错误并给出正确的写法：\n\n{request.content}",
        'example': f"请为以下内容提供2-3个实用的例句：\n\n{request.content}",
        'translate': f"请将以下内容翻译成中文，并解释其中的关键词：\n\n{request.content}"
    }
    
    prompt = prompts.get(request.action, prompts['explain'])
    
    if request.context:
        prompt = f"上下文：{request.context}\n\n{prompt}"
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.post(
                "https://api.siliconflow.cn/v1/chat/completions",
                headers={
                    "Authorization": f"Bearer {api_key}",
                    "Content-Type": "application/json"
                },
                json={
                    "model": "deepseek-ai/DeepSeek-V3",
                    "messages": [
                        {
                            "role": "system",
                            "content": "你是一位专业的英语学习助手，擅长解释语法、词汇用法、提供例句和学习建议。请用简洁、易懂的中文回答问题，适当使用emoji让回答更生动。"
                        },
                        {
                            "role": "user",
                            "content": prompt
                        }
                    ],
                    "temperature": 0.7,
                    "max_tokens": 1000
                }
            )
            
            if response.status_code == 200:
                data = response.json()
                ai_response = data["choices"][0]["message"]["content"]
                return {
                    "success": True,
                    "response": ai_response,
                    "action": request.action
                }
            else:
                # API调用失败，返回模拟响应
                return get_mock_response(request)
                
    except Exception as e:
        print(f"AI API调用失败: {e}")
        return get_mock_response(request)


def get_mock_response(request: AIAssistRequest):
    """生成模拟的AI响应（当API不可用时）"""
    mock_responses = {
        'explain': f"📚 **解释**\n\n关于「{request.content[:50]}...」：\n\n这是一个很好的学习要点！建议你：\n1. 多阅读相关例句\n2. 尝试自己造句练习\n3. 在实际对话中使用\n\n💡 小提示：学习语言最重要的是多练习！",
        'summarize': f"📝 **总结**\n\n核心要点：\n• 这段内容主要讲述了重要的学习概念\n• 建议重点记忆关键词汇\n• 可以结合例句加深理解",
        'expand': f"🔍 **扩展学习**\n\n关于这个主题，你还可以了解：\n\n1. **相关词汇**：学习同义词和反义词\n2. **使用场景**：正式/非正式场合的区别\n3. **常见搭配**：固定搭配和习惯用法\n\n📖 推荐进一步阅读相关文章！",
        'correct': f"✅ **语法检查**\n\n你的内容整体不错！\n\n建议注意：\n• 时态的一致性\n• 主谓一致\n• 冠词的使用\n\n继续保持学习！💪",
        'example': f"💬 **例句**\n\n1. This is a good example sentence.\n   这是一个很好的例句。\n\n2. Practice makes perfect.\n   熟能生巧。\n\n3. Keep up the good work!\n   继续保持！",
        'translate': f"🌐 **翻译**\n\n原文翻译：\n{request.content[:100]}...\n\n关键词解析：\n• 注意上下文语境\n• 考虑文化差异\n• 选择合适的表达方式"
    }
    
    return {
        "success": True,
        "response": mock_responses.get(request.action, mock_responses['explain']),
        "action": request.action,
        "is_mock": True
    }


# ==================== 笔记类别管理 ====================

@router.get("/categories/list", response_model=List[NoteCategoryResponse])
async def get_categories(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户的所有笔记类别"""
    categories = db.query(NoteCategory).filter(
        NoteCategory.user_id == current_user.id
    ).order_by(NoteCategory.sort_order).all()
    
    # 计算每个类别的笔记数量
    result = []
    for cat in categories:
        count = db.query(Note).filter(
            Note.user_id == current_user.id,
            Note.category == cat.name
        ).count()
        cat_dict = {
            "id": cat.id,
            "user_id": cat.user_id,
            "name": cat.name,
            "icon": cat.icon,
            "color": cat.color,
            "sort_order": cat.sort_order,
            "is_visible": cat.is_visible,
            "note_count": count,
            "created_at": cat.created_at
        }
        result.append(cat_dict)
    
    return result


@router.post("/categories/create", response_model=NoteCategoryResponse)
async def create_category(
    category_data: NoteCategoryCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建新类别"""
    # 检查同名类别
    existing = db.query(NoteCategory).filter(
        NoteCategory.user_id == current_user.id,
        NoteCategory.name == category_data.name
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="类别名称已存在")
    
    category = NoteCategory(
        user_id=current_user.id,
        name=category_data.name,
        icon=category_data.icon,
        color=category_data.color,
        sort_order=category_data.sort_order,
        is_visible=category_data.is_visible
    )
    db.add(category)
    db.commit()
    db.refresh(category)
    
    return {
        **category.__dict__,
        "note_count": 0
    }


@router.put("/categories/{category_id}", response_model=NoteCategoryResponse)
async def update_category(
    category_id: int,
    category_data: NoteCategoryUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新类别"""
    category = db.query(NoteCategory).filter(
        NoteCategory.id == category_id,
        NoteCategory.user_id == current_user.id
    ).first()
    
    if not category:
        raise HTTPException(status_code=404, detail="类别不存在")
    
    old_name = category.name
    
    if category_data.name is not None:
        category.name = category_data.name
        # 更新所有使用该类别的笔记
        db.query(Note).filter(
            Note.user_id == current_user.id,
            Note.category == old_name
        ).update({"category": category_data.name})
    if category_data.icon is not None:
        category.icon = category_data.icon
    if category_data.color is not None:
        category.color = category_data.color
    if category_data.sort_order is not None:
        category.sort_order = category_data.sort_order
    if category_data.is_visible is not None:
        category.is_visible = category_data.is_visible
    
    db.commit()
    db.refresh(category)
    
    count = db.query(Note).filter(
        Note.user_id == current_user.id,
        Note.category == category.name
    ).count()
    
    return {
        **category.__dict__,
        "note_count": count
    }


@router.delete("/categories/{category_id}")
async def delete_category(
    category_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除类别"""
    category = db.query(NoteCategory).filter(
        NoteCategory.id == category_id,
        NoteCategory.user_id == current_user.id
    ).first()
    
    if not category:
        raise HTTPException(status_code=404, detail="类别不存在")
    
    # 将该类别的笔记移到 general
    db.query(Note).filter(
        Note.user_id == current_user.id,
        Note.category == category.name
    ).update({"category": "general"})
    
    db.delete(category)
    db.commit()
    return {"message": "删除成功"}


# ==================== 笔记标签管理 ====================

@router.get("/tags/list", response_model=List[NoteTagResponse])
async def get_tags(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户的所有标签"""
    tags = db.query(NoteTag).filter(
        NoteTag.user_id == current_user.id
    ).all()
    
    result = []
    for tag in tags:
        count = db.query(NoteTagRelation).filter(
            NoteTagRelation.tag_id == tag.id
        ).count()
        result.append({
            "id": tag.id,
            "user_id": tag.user_id,
            "name": tag.name,
            "color": tag.color,
            "note_count": count,
            "created_at": tag.created_at
        })
    
    return result


@router.post("/tags/create", response_model=NoteTagResponse)
async def create_tag(
    tag_data: NoteTagCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建新标签"""
    existing = db.query(NoteTag).filter(
        NoteTag.user_id == current_user.id,
        NoteTag.name == tag_data.name
    ).first()
    
    if existing:
        raise HTTPException(status_code=400, detail="标签名称已存在")
    
    tag = NoteTag(
        user_id=current_user.id,
        name=tag_data.name,
        color=tag_data.color
    )
    db.add(tag)
    db.commit()
    db.refresh(tag)
    
    return {
        **tag.__dict__,
        "note_count": 0
    }


@router.put("/tags/{tag_id}", response_model=NoteTagResponse)
async def update_tag(
    tag_id: int,
    tag_data: NoteTagUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新标签"""
    tag = db.query(NoteTag).filter(
        NoteTag.id == tag_id,
        NoteTag.user_id == current_user.id
    ).first()
    
    if not tag:
        raise HTTPException(status_code=404, detail="标签不存在")
    
    if tag_data.name is not None:
        tag.name = tag_data.name
    if tag_data.color is not None:
        tag.color = tag_data.color
    
    db.commit()
    db.refresh(tag)
    
    count = db.query(NoteTagRelation).filter(
        NoteTagRelation.tag_id == tag.id
    ).count()
    
    return {
        **tag.__dict__,
        "note_count": count
    }


@router.delete("/tags/{tag_id}")
async def delete_tag(
    tag_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除标签"""
    tag = db.query(NoteTag).filter(
        NoteTag.id == tag_id,
        NoteTag.user_id == current_user.id
    ).first()
    
    if not tag:
        raise HTTPException(status_code=404, detail="标签不存在")
    
    # 删除关联关系
    db.query(NoteTagRelation).filter(
        NoteTagRelation.tag_id == tag_id
    ).delete()
    
    db.delete(tag)
    db.commit()
    return {"message": "删除成功"}


@router.post("/{note_id}/tags/{tag_id}")
async def add_tag_to_note(
    note_id: int,
    tag_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """为笔记添加标签"""
    note = db.query(Note).filter(
        Note.id == note_id,
        Note.user_id == current_user.id
    ).first()
    
    if not note:
        raise HTTPException(status_code=404, detail="笔记不存在")
    
    tag = db.query(NoteTag).filter(
        NoteTag.id == tag_id,
        NoteTag.user_id == current_user.id
    ).first()
    
    if not tag:
        raise HTTPException(status_code=404, detail="标签不存在")
    
    # 检查是否已存在
    existing = db.query(NoteTagRelation).filter(
        NoteTagRelation.note_id == note_id,
        NoteTagRelation.tag_id == tag_id
    ).first()
    
    if existing:
        return {"message": "标签已存在"}
    
    relation = NoteTagRelation(note_id=note_id, tag_id=tag_id)
    db.add(relation)
    db.commit()
    return {"message": "添加成功"}


@router.delete("/{note_id}/tags/{tag_id}")
async def remove_tag_from_note(
    note_id: int,
    tag_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """从笔记移除标签"""
    relation = db.query(NoteTagRelation).filter(
        NoteTagRelation.note_id == note_id,
        NoteTagRelation.tag_id == tag_id
    ).first()
    
    if relation:
        db.delete(relation)
        db.commit()
    
    return {"message": "移除成功"}


@router.get("/{note_id}/tags", response_model=List[NoteTagResponse])
async def get_note_tags(
    note_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取笔记的所有标签"""
    relations = db.query(NoteTagRelation).filter(
        NoteTagRelation.note_id == note_id
    ).all()
    
    tag_ids = [r.tag_id for r in relations]
    tags = db.query(NoteTag).filter(NoteTag.id.in_(tag_ids)).all()
    
    return [{
        "id": tag.id,
        "user_id": tag.user_id,
        "name": tag.name,
        "color": tag.color,
        "note_count": 0,
        "created_at": tag.created_at
    } for tag in tags]


@router.get("/by-tag/{tag_id}", response_model=List[NoteResponse])
async def get_notes_by_tag(
    tag_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取某标签下的所有笔记"""
    relations = db.query(NoteTagRelation).filter(
        NoteTagRelation.tag_id == tag_id
    ).all()
    
    note_ids = [r.note_id for r in relations]
    notes = db.query(Note).filter(
        Note.id.in_(note_ids),
        Note.user_id == current_user.id
    ).order_by(Note.updated_at.desc()).all()
    
    return notes


# ==================== 单个笔记操作 (动态路由放最后，避免路径冲突) ====================

@router.post("/", response_model=NoteResponse)
async def create_note(
    note_data: NoteCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建笔记"""
    note = Note(
        user_id=current_user.id,
        title=note_data.title,
        content=note_data.content,
        word_id=note_data.word_id,
        tags=note_data.tags,
        category=note_data.category,
        is_starred=False
    )
    db.add(note)
    db.commit()
    db.refresh(note)
    return note


@router.get("/{note_id}", response_model=NoteResponse)
async def get_note(
    note_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取单个笔记"""
    note = db.query(Note).filter(
        Note.id == note_id,
        Note.user_id == current_user.id
    ).first()
    
    if not note:
        raise HTTPException(status_code=404, detail="笔记不存在")
    
    return note


@router.put("/{note_id}", response_model=NoteResponse)
async def update_note(
    note_id: int,
    note_data: NoteUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新笔记"""
    note = db.query(Note).filter(
        Note.id == note_id,
        Note.user_id == current_user.id
    ).first()
    
    if not note:
        raise HTTPException(status_code=404, detail="笔记不存在")
    
    if note_data.title is not None:
        note.title = note_data.title
    if note_data.content is not None:
        note.content = note_data.content
    if note_data.word_id is not None:
        note.word_id = note_data.word_id
    if note_data.tags is not None:
        note.tags = note_data.tags
    if note_data.category is not None:
        note.category = note_data.category
    if note_data.is_starred is not None:
        note.is_starred = note_data.is_starred
    
    note.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(note)
    return note


@router.delete("/{note_id}")
async def delete_note(
    note_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除笔记"""
    note = db.query(Note).filter(
        Note.id == note_id,
        Note.user_id == current_user.id
    ).first()
    
    if not note:
        raise HTTPException(status_code=404, detail="笔记不存在")
    
    db.delete(note)
    db.commit()
    return {"message": "删除成功"}


@router.put("/{note_id}/star")
async def toggle_star(
    note_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """切换收藏状态"""
    note = db.query(Note).filter(
        Note.id == note_id,
        Note.user_id == current_user.id
    ).first()
    
    if not note:
        raise HTTPException(status_code=404, detail="笔记不存在")
    
    note.is_starred = not note.is_starred
    db.commit()
    
    return {"is_starred": note.is_starred}


@router.post("/{note_id}/generate-summary")
async def generate_summary(
    note_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """为笔记生成AI摘要"""
    note = db.query(Note).filter(
        Note.id == note_id,
        Note.user_id == current_user.id
    ).first()
    
    if not note:
        raise HTTPException(status_code=404, detail="笔记不存在")
    
    # 调用AI生成摘要
    request = AIAssistRequest(content=note.content, action='summarize')
    result = await ai_assist(request, current_user)
    
    if result.get("success"):
        note.ai_summary = result["response"]
        db.commit()
        return {"summary": result["response"]}
    
    raise HTTPException(status_code=500, detail="生成摘要失败")
