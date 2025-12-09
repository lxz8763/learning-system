"""
资料助手 API
支持文件上传、解析、AI分析、问答等功能
"""
import os
import uuid
import aiofiles
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Query, BackgroundTasks
from sqlalchemy.orm import Session
from sqlalchemy import desc
from typing import Optional, List
from pydantic import BaseModel

from app.core.database import get_db
from app.core.config import settings
from app.services.auth_service import get_current_user
from app.services.document_parser import DocumentParser
from app.models.user import User
from app.models.document import UserDocument, DocumentConversation

router = APIRouter()

# 文件存储目录
UPLOAD_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "uploads", "documents")
os.makedirs(UPLOAD_DIR, exist_ok=True)

# 文件大小限制（50MB）
MAX_FILE_SIZE = 50 * 1024 * 1024


# ==================== Pydantic 模型 ====================

class DocumentResponse(BaseModel):
    id: int
    filename: str
    file_type: str
    file_size: int
    status: str
    title: Optional[str]
    subject: Optional[str]
    page_count: int
    word_count: int
    summary: Optional[str]
    key_points: Optional[List[dict]]
    created_at: datetime
    
    class Config:
        from_attributes = True


class DocumentDetailResponse(DocumentResponse):
    content: Optional[str]
    error_message: Optional[str]
    tags: Optional[List[str]]


class AskQuestionRequest(BaseModel):
    question: str


class ConversationResponse(BaseModel):
    id: int
    question: str
    answer: Optional[str]
    created_at: datetime


class GenerateNoteRequest(BaseModel):
    title: Optional[str] = None
    category_id: Optional[int] = None
    category: Optional[str] = None  # 支持直接传递分类名称


class UpdateDocumentRequest(BaseModel):
    title: Optional[str] = None
    subject: Optional[str] = None
    tags: Optional[List[str]] = None


# ==================== API 端点 ====================

@router.post("/upload", response_model=DocumentResponse)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    subject: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """上传文档"""
    # 检查文件类型
    if not DocumentParser.is_supported(file.filename):
        raise HTTPException(
            status_code=400,
            detail=f"不支持的文件类型。支持的类型: PDF, PPTX, DOCX, TXT"
        )
    
    # 检查文件大小
    content = await file.read()
    if len(content) > MAX_FILE_SIZE:
        raise HTTPException(
            status_code=400,
            detail=f"文件大小超过限制（最大50MB）"
        )
    
    # 生成唯一文件名
    file_ext = os.path.splitext(file.filename)[1].lower()
    unique_filename = f"{uuid.uuid4().hex}{file_ext}"
    file_path = os.path.join(UPLOAD_DIR, unique_filename)
    
    # 保存文件
    async with aiofiles.open(file_path, 'wb') as f:
        await f.write(content)
    
    # 创建文档记录
    file_type = DocumentParser.get_file_type(file.filename)
    doc = UserDocument(
        user_id=current_user.id,
        filename=file.filename,
        file_path=file_path,
        file_type=file_type,
        file_size=len(content),
        status="processing",
        subject=subject
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)
    
    # 后台解析文档
    background_tasks.add_task(parse_document_task, doc.id)
    
    return doc


async def parse_document_task(document_id: int):
    """后台解析文档任务"""
    from app.core.database import SessionLocal
    
    db = SessionLocal()
    try:
        doc = db.query(UserDocument).filter(UserDocument.id == document_id).first()
        if not doc:
            return
        
        try:
            # 解析文档
            result = await DocumentParser.parse(doc.file_path, doc.file_type)
            
            doc.content = result.get('content', '')
            doc.page_count = result.get('page_count', 0)
            doc.word_count = result.get('word_count', 0)
            doc.title = result.get('title') or doc.filename
            doc.status = "completed"
            
            db.commit()
            
        except Exception as e:
            doc.status = "failed"
            doc.error_message = str(e)
            db.commit()
            
    finally:
        db.close()


@router.get("/list", response_model=List[DocumentResponse])
async def get_documents(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    subject: Optional[str] = None,
    status: Optional[str] = None,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取文档列表"""
    query = db.query(UserDocument).filter(
        UserDocument.user_id == current_user.id,
        UserDocument.is_deleted == False
    )
    
    if subject:
        query = query.filter(UserDocument.subject == subject)
    if status:
        query = query.filter(UserDocument.status == status)
    
    docs = query.order_by(desc(UserDocument.created_at)).offset(skip).limit(limit).all()
    return docs


@router.get("/{document_id}", response_model=DocumentDetailResponse)
async def get_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取文档详情"""
    doc = db.query(UserDocument).filter(
        UserDocument.id == document_id,
        UserDocument.user_id == current_user.id,
        UserDocument.is_deleted == False
    ).first()
    
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    return doc


@router.put("/{document_id}", response_model=DocumentResponse)
async def update_document(
    document_id: int,
    data: UpdateDocumentRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新文档信息"""
    doc = db.query(UserDocument).filter(
        UserDocument.id == document_id,
        UserDocument.user_id == current_user.id,
        UserDocument.is_deleted == False
    ).first()
    
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    if data.title is not None:
        doc.title = data.title
    if data.subject is not None:
        doc.subject = data.subject
    if data.tags is not None:
        doc.tags = data.tags
    
    db.commit()
    db.refresh(doc)
    return doc


@router.delete("/{document_id}")
async def delete_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除文档"""
    doc = db.query(UserDocument).filter(
        UserDocument.id == document_id,
        UserDocument.user_id == current_user.id
    ).first()
    
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    # 软删除
    doc.is_deleted = True
    db.commit()
    
    return {"message": "删除成功"}


@router.post("/{document_id}/analyze")
async def analyze_document(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """AI分析文档，提取重点"""
    doc = db.query(UserDocument).filter(
        UserDocument.id == document_id,
        UserDocument.user_id == current_user.id,
        UserDocument.is_deleted == False
    ).first()
    
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    if doc.status != "completed":
        raise HTTPException(status_code=400, detail="文档尚未解析完成")
    
    if not doc.content:
        raise HTTPException(status_code=400, detail="文档内容为空")
    
    # 调用AI分析
    from app.services.ai_service import AIService
    
    # 截取内容（避免超出token限制）
    content_preview = doc.content[:8000] if len(doc.content) > 8000 else doc.content
    
    prompt = f"""请分析以下文档内容，提取重点并生成摘要。

文档标题：{doc.title or doc.filename}
文档类型：{doc.file_type}
文档内容：
{content_preview}

请按以下格式返回（使用JSON格式）：
{{
    "summary": "文档的整体摘要，200字左右",
    "key_points": [
        {{"title": "重点1标题", "content": "重点1详细内容"}},
        {{"title": "重点2标题", "content": "重点2详细内容"}},
        ...
    ]
}}

注意：
1. 摘要要概括文档的核心内容
2. 重点提取5-10个最重要的知识点
3. 每个重点要有标题和详细说明
4. 只返回JSON，不要有其他内容
"""
    
    try:
        ai_service = AIService()
        response = await ai_service.chat(
            messages=[{"role": "user", "content": prompt}],
            system_prompt="你是一个专业的学习助手，擅长分析文档并提取重点。请严格按照要求的JSON格式返回结果。"
        )
        
        # 解析AI返回的JSON
        import json
        import re
        
        # 尝试提取JSON
        json_match = re.search(r'\{[\s\S]*\}', response)
        if json_match:
            result = json.loads(json_match.group())
            doc.summary = result.get('summary', '')
            doc.key_points = result.get('key_points', [])
            db.commit()
            
            return {
                "message": "分析完成",
                "summary": doc.summary,
                "key_points": doc.key_points
            }
        else:
            raise Exception("AI返回格式错误")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"AI分析失败: {str(e)}")


@router.post("/{document_id}/ask", response_model=ConversationResponse)
async def ask_question(
    document_id: int,
    data: AskQuestionRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """基于文档进行问答"""
    doc = db.query(UserDocument).filter(
        UserDocument.id == document_id,
        UserDocument.user_id == current_user.id,
        UserDocument.is_deleted == False
    ).first()
    
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    if doc.status != "completed" or not doc.content:
        raise HTTPException(status_code=400, detail="文档尚未解析完成")
    
    # 获取之前的对话历史
    history = db.query(DocumentConversation).filter(
        DocumentConversation.document_id == document_id
    ).order_by(desc(DocumentConversation.created_at)).limit(5).all()
    
    # 构建上下文
    context_parts = [f"文档标题：{doc.title or doc.filename}"]
    if doc.summary:
        context_parts.append(f"文档摘要：{doc.summary}")
    
    # 截取相关内容
    content_preview = doc.content[:6000] if len(doc.content) > 6000 else doc.content
    context_parts.append(f"文档内容：\n{content_preview}")
    
    context = '\n\n'.join(context_parts)
    
    # 构建消息
    messages = []
    
    # 添加历史对话
    for conv in reversed(history):
        messages.append({"role": "user", "content": conv.question})
        if conv.answer:
            messages.append({"role": "assistant", "content": conv.answer})
    
    # 添加当前问题
    messages.append({
        "role": "user",
        "content": f"基于以下文档内容回答问题：\n\n{context}\n\n问题：{data.question}"
    })
    
    # 调用AI
    from app.services.ai_service import AIService
    
    try:
        ai_service = AIService()
        answer = await ai_service.chat(
            messages=messages,
            system_prompt="你是一个专业的学习助手，负责根据用户上传的文档内容回答问题。请基于文档内容给出准确、详细的回答。如果文档中没有相关信息，请明确告知用户。"
        )
        
        # 保存对话
        conversation = DocumentConversation(
            document_id=document_id,
            user_id=current_user.id,
            question=data.question,
            answer=answer
        )
        db.add(conversation)
        db.commit()
        db.refresh(conversation)
        
        return conversation
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"问答失败: {str(e)}")


@router.get("/{document_id}/conversations", response_model=List[ConversationResponse])
async def get_conversations(
    document_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取文档的对话历史"""
    doc = db.query(UserDocument).filter(
        UserDocument.id == document_id,
        UserDocument.user_id == current_user.id
    ).first()
    
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    conversations = db.query(DocumentConversation).filter(
        DocumentConversation.document_id == document_id
    ).order_by(DocumentConversation.created_at).all()
    
    return conversations


@router.post("/{document_id}/generate-note")
async def generate_note(
    document_id: int,
    data: GenerateNoteRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """根据文档生成笔记"""
    doc = db.query(UserDocument).filter(
        UserDocument.id == document_id,
        UserDocument.user_id == current_user.id,
        UserDocument.is_deleted == False
    ).first()
    
    if not doc:
        raise HTTPException(status_code=404, detail="文档不存在")
    
    if not doc.summary and not doc.key_points:
        raise HTTPException(status_code=400, detail="请先进行AI分析")
    
    # 生成笔记内容
    note_content = f"# {data.title or doc.title or doc.filename}\n\n"
    
    if doc.summary:
        note_content += f"## 📝 摘要\n\n{doc.summary}\n\n"
    
    if doc.key_points:
        note_content += "## 🎯 重点内容\n\n"
        for i, point in enumerate(doc.key_points, 1):
            note_content += f"### {i}. {point.get('title', f'要点{i}')}\n\n"
            note_content += f"{point.get('content', '')}\n\n"
    
    note_content += f"\n---\n\n*此笔记由资料助手自动生成，来源文档：{doc.filename}*"
    
    # 使用原生 SQL 创建笔记（因为数据库表结构与模型不完全一致）
    from sqlalchemy import text
    from datetime import datetime
    
    note_title = data.title or f"【笔记】{doc.title or doc.filename}"
    now = datetime.utcnow()
    
    # 获取分类名称 - 优先使用直接传递的分类名称，其次使用 category_id 查询
    category_name = "general"  # 默认分类
    if data.category:
        # 直接使用传递的分类名称
        category_name = data.category
    elif data.category_id:
        from app.models.learning import NoteCategory
        category = db.query(NoteCategory).filter(
            NoteCategory.id == data.category_id,
            NoteCategory.user_id == current_user.id
        ).first()
        if category:
            category_name = category.name
    
    result = db.execute(
        text("""
            INSERT INTO notes (user_id, title, content, category, is_starred, created_at, updated_at)
            VALUES (:user_id, :title, :content, :category, :is_starred, :created_at, :updated_at)
        """),
        {
            "user_id": current_user.id,
            "title": note_title,
            "content": note_content,
            "category": category_name,
            "is_starred": False,
            "created_at": now,
            "updated_at": now
        }
    )
    db.commit()
    
    # 获取新创建的笔记 ID
    note_id = result.lastrowid
    
    # 关联笔记
    doc.generated_note_id = note_id
    db.commit()
    
    return {
        "message": "笔记生成成功",
        "note_id": note_id,
        "title": note_title
    }


@router.get("/stats/overview")
async def get_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取统计信息"""
    total = db.query(UserDocument).filter(
        UserDocument.user_id == current_user.id,
        UserDocument.is_deleted == False
    ).count()
    
    completed = db.query(UserDocument).filter(
        UserDocument.user_id == current_user.id,
        UserDocument.is_deleted == False,
        UserDocument.status == "completed"
    ).count()
    
    analyzed = db.query(UserDocument).filter(
        UserDocument.user_id == current_user.id,
        UserDocument.is_deleted == False,
        UserDocument.summary != None
    ).count()
    
    # 按类型统计
    from sqlalchemy import func
    type_stats = db.query(
        UserDocument.file_type,
        func.count(UserDocument.id)
    ).filter(
        UserDocument.user_id == current_user.id,
        UserDocument.is_deleted == False
    ).group_by(UserDocument.file_type).all()
    
    return {
        "total_documents": total,
        "completed_documents": completed,
        "analyzed_documents": analyzed,
        "by_type": {t: c for t, c in type_stats}
    }
