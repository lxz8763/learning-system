"""
AI 学习顾问 API
"""
import json
import asyncio
from datetime import datetime, date
from typing import Optional, List
from fastapi import APIRouter, Depends, HTTPException, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import desc, func
from pydantic import BaseModel

from app.core.database import get_db
from app.services.auth_service import get_current_user
from app.models.user import User
from app.models.ai_advisor import AIAdvisor, AIConversation, AIMessage, AIUsageLog

router = APIRouter(prefix="/ai", tags=["AI顾问"])


# ============ Pydantic 模型 ============

class ConversationCreate(BaseModel):
    advisor_id: int
    title: Optional[str] = "新对话"


class MessageCreate(BaseModel):
    conversation_id: int
    content: str


class ChatRequest(BaseModel):
    conversation_id: int
    message: str


# ============ 顾问角色 API ============

@router.get("/advisors")
async def get_advisors(
    category: Optional[str] = None,
    db: Session = Depends(get_db)
):
    """获取所有 AI 顾问角色"""
    query = db.query(AIAdvisor).filter(AIAdvisor.is_active == True)
    
    if category:
        query = query.filter(AIAdvisor.category == category)
    
    advisors = query.order_by(AIAdvisor.sort_order).all()
    
    return [
        {
            "id": a.id,
            "name": a.name,
            "avatar": a.avatar,
            "description": a.description,
            "category": a.category,
            "greeting": a.greeting,
            "suggestedQuestions": json.loads(a.suggested_questions) if a.suggested_questions else [],
            "chatCount": a.chat_count
        }
        for a in advisors
    ]


@router.get("/advisors/{advisor_id}")
async def get_advisor(
    advisor_id: int,
    db: Session = Depends(get_db)
):
    """获取单个顾问详情"""
    advisor = db.query(AIAdvisor).filter(AIAdvisor.id == advisor_id).first()
    if not advisor:
        raise HTTPException(status_code=404, detail="顾问不存在")
    
    return {
        "id": advisor.id,
        "name": advisor.name,
        "avatar": advisor.avatar,
        "description": advisor.description,
        "category": advisor.category,
        "greeting": advisor.greeting,
        "suggestedQuestions": json.loads(advisor.suggested_questions) if advisor.suggested_questions else [],
        "chatCount": advisor.chat_count
    }


# ============ 会话管理 API ============

@router.get("/conversations")
async def get_conversations(
    advisor_id: Optional[int] = None,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=50),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """获取用户的对话列表"""
    query = db.query(AIConversation).filter(
        AIConversation.user_id == user.id,
        AIConversation.is_archived == False
    )
    
    if advisor_id:
        query = query.filter(AIConversation.advisor_id == advisor_id)
    
    total = query.count()
    conversations = query.order_by(
        desc(AIConversation.is_pinned),
        desc(AIConversation.updated_at)
    ).offset((page - 1) * page_size).limit(page_size).all()
    
    result = []
    for conv in conversations:
        advisor = db.query(AIAdvisor).filter(AIAdvisor.id == conv.advisor_id).first()
        # 获取最后一条消息
        last_message = db.query(AIMessage).filter(
            AIMessage.conversation_id == conv.id
        ).order_by(desc(AIMessage.created_at)).first()
        
        result.append({
            "id": conv.id,
            "title": conv.title,
            "advisorId": conv.advisor_id,
            "advisorName": advisor.name if advisor else "未知",
            "advisorAvatar": advisor.avatar if advisor else "🤖",
            "messageCount": conv.message_count,
            "isPinned": conv.is_pinned,
            "lastMessage": last_message.content[:50] if last_message else "",
            "updatedAt": conv.updated_at.isoformat() if conv.updated_at else None,
            "createdAt": conv.created_at.isoformat() if conv.created_at else None
        })
    
    return {
        "items": result,
        "total": total
    }


@router.post("/conversations")
async def create_conversation(
    data: ConversationCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """创建新对话"""
    # 验证顾问是否存在
    advisor = db.query(AIAdvisor).filter(AIAdvisor.id == data.advisor_id).first()
    if not advisor:
        raise HTTPException(status_code=404, detail="顾问不存在")
    
    # 创建会话
    conversation = AIConversation(
        user_id=user.id,
        advisor_id=data.advisor_id,
        title=data.title or f"与{advisor.name}的对话"
    )
    db.add(conversation)
    db.commit()
    db.refresh(conversation)
    
    # 添加顾问的开场白作为第一条消息
    greeting_message = AIMessage(
        conversation_id=conversation.id,
        role="assistant",
        content=advisor.greeting
    )
    db.add(greeting_message)
    conversation.message_count = 1
    db.commit()
    
    return {
        "id": conversation.id,
        "title": conversation.title,
        "advisorId": advisor.id,
        "advisorName": advisor.name,
        "advisorAvatar": advisor.avatar,
        "greeting": advisor.greeting,
        "suggestedQuestions": json.loads(advisor.suggested_questions) if advisor.suggested_questions else []
    }


@router.get("/conversations/{conversation_id}")
async def get_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """获取单个对话详情"""
    conversation = db.query(AIConversation).filter(
        AIConversation.id == conversation_id,
        AIConversation.user_id == user.id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="对话不存在")
    
    advisor = db.query(AIAdvisor).filter(AIAdvisor.id == conversation.advisor_id).first()
    
    return {
        "id": conversation.id,
        "title": conversation.title,
        "advisorId": conversation.advisor_id,
        "advisorName": advisor.name if advisor else "未知",
        "advisorAvatar": advisor.avatar if advisor else "🤖",
        "messageCount": conversation.message_count,
        "isPinned": conversation.is_pinned,
        "createdAt": conversation.created_at.isoformat() if conversation.created_at else None
    }


@router.delete("/conversations/{conversation_id}")
async def delete_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """删除对话"""
    conversation = db.query(AIConversation).filter(
        AIConversation.id == conversation_id,
        AIConversation.user_id == user.id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="对话不存在")
    
    # 删除相关消息
    db.query(AIMessage).filter(AIMessage.conversation_id == conversation_id).delete()
    # 删除会话
    db.delete(conversation)
    db.commit()
    
    return {"message": "删除成功"}


@router.put("/conversations/{conversation_id}/pin")
async def toggle_pin_conversation(
    conversation_id: int,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """切换对话置顶状态"""
    conversation = db.query(AIConversation).filter(
        AIConversation.id == conversation_id,
        AIConversation.user_id == user.id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="对话不存在")
    
    conversation.is_pinned = not conversation.is_pinned
    db.commit()
    
    return {"isPinned": conversation.is_pinned}


@router.put("/conversations/{conversation_id}/title")
async def update_conversation_title(
    conversation_id: int,
    title: str = Query(..., min_length=1, max_length=100),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """更新对话标题"""
    conversation = db.query(AIConversation).filter(
        AIConversation.id == conversation_id,
        AIConversation.user_id == user.id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="对话不存在")
    
    conversation.title = title
    db.commit()
    
    return {"title": conversation.title}


# ============ 消息 API ============

@router.get("/conversations/{conversation_id}/messages")
async def get_messages(
    conversation_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=100),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """获取对话消息列表"""
    # 验证会话归属
    conversation = db.query(AIConversation).filter(
        AIConversation.id == conversation_id,
        AIConversation.user_id == user.id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="对话不存在")
    
    total = db.query(AIMessage).filter(AIMessage.conversation_id == conversation_id).count()
    messages = db.query(AIMessage).filter(
        AIMessage.conversation_id == conversation_id
    ).order_by(AIMessage.created_at).offset((page - 1) * page_size).limit(page_size).all()
    
    return {
        "items": [
            {
                "id": m.id,
                "role": m.role,
                "content": m.content,
                "isError": m.is_error,
                "createdAt": m.created_at.isoformat() if m.created_at else None
            }
            for m in messages
        ],
        "total": total
    }


# ============ 聊天 API ============

@router.post("/chat")
async def chat(
    data: ChatRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """发送消息并获取 AI 回复（非流式）"""
    # 验证会话
    conversation = db.query(AIConversation).filter(
        AIConversation.id == data.conversation_id,
        AIConversation.user_id == user.id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="对话不存在")
    
    # 获取顾问
    advisor = db.query(AIAdvisor).filter(AIAdvisor.id == conversation.advisor_id).first()
    if not advisor:
        raise HTTPException(status_code=404, detail="顾问不存在")
    
    # 检查每日使用限额
    today_start = datetime.combine(date.today(), datetime.min.time())
    today_usage = db.query(func.count(AIUsageLog.id)).filter(
        AIUsageLog.user_id == user.id,
        AIUsageLog.created_at >= today_start
    ).scalar()
    
    # 从系统设置获取限额（这里先硬编码，后面可以改成读取设置）
    daily_limit = 50
    if daily_limit > 0 and today_usage >= daily_limit:
        raise HTTPException(status_code=429, detail="今日对话次数已达上限")
    
    # 保存用户消息
    user_message = AIMessage(
        conversation_id=conversation.id,
        role="user",
        content=data.message
    )
    db.add(user_message)
    db.commit()
    
    # 获取历史消息（最多取最近10条作为上下文）
    history_messages = db.query(AIMessage).filter(
        AIMessage.conversation_id == conversation.id
    ).order_by(desc(AIMessage.created_at)).limit(10).all()
    history_messages.reverse()
    
    # 构建消息列表
    messages = [{"role": "system", "content": advisor.system_prompt}]
    for msg in history_messages:
        messages.append({"role": msg.role, "content": msg.content})
    
    # 调用 AI API
    try:
        ai_response = await call_ai_api(messages, db)
    except Exception as e:
        # 保存错误消息
        error_message = AIMessage(
            conversation_id=conversation.id,
            role="assistant",
            content=f"抱歉，AI 服务暂时不可用。错误：{str(e)}",
            is_error=True
        )
        db.add(error_message)
        conversation.message_count += 2
        conversation.updated_at = datetime.utcnow()
        db.commit()
        
        raise HTTPException(status_code=500, detail=f"AI 服务错误：{str(e)}")
    
    # 保存 AI 回复
    assistant_message = AIMessage(
        conversation_id=conversation.id,
        role="assistant",
        content=ai_response
    )
    db.add(assistant_message)
    
    # 更新统计
    conversation.message_count += 2
    conversation.updated_at = datetime.utcnow()
    advisor.chat_count += 1
    
    # 如果是第一轮对话（之前只有系统欢迎消息），生成标题
    if conversation.message_count <= 3:  # 欢迎消息 + 用户消息 + AI回复
        try:
            new_title = await generate_conversation_title(data.message, ai_response, db)
            conversation.title = new_title
        except Exception as e:
            print(f"生成标题失败: {e}")
    
    # 记录使用日志
    usage_log = AIUsageLog(
        user_id=user.id,
        advisor_id=advisor.id,
        conversation_id=conversation.id
    )
    db.add(usage_log)
    
    db.commit()
    
    return {
        "message": {
            "id": assistant_message.id,
            "role": "assistant",
            "content": ai_response,
            "createdAt": assistant_message.created_at.isoformat()
        },
        "conversationTitle": conversation.title
    }


@router.post("/chat/stream")
async def chat_stream(
    data: ChatRequest,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """发送消息并获取 AI 流式回复"""
    # 提前获取 user.id，避免在异步生成器中访问分离的对象
    user_id = user.id
    
    # 验证会话
    conversation = db.query(AIConversation).filter(
        AIConversation.id == data.conversation_id,
        AIConversation.user_id == user_id
    ).first()
    
    if not conversation:
        raise HTTPException(status_code=404, detail="对话不存在")
    
    # 获取顾问
    advisor = db.query(AIAdvisor).filter(AIAdvisor.id == conversation.advisor_id).first()
    if not advisor:
        raise HTTPException(status_code=404, detail="顾问不存在")
    
    # 保存用户消息
    user_message = AIMessage(
        conversation_id=conversation.id,
        role="user",
        content=data.message
    )
    db.add(user_message)
    db.commit()
    db.refresh(user_message)
    
    # 获取历史消息
    history_messages = db.query(AIMessage).filter(
        AIMessage.conversation_id == conversation.id
    ).order_by(desc(AIMessage.created_at)).limit(10).all()
    history_messages.reverse()
    
    # 构建消息列表
    messages = [{"role": "system", "content": advisor.system_prompt}]
    for msg in history_messages:
        messages.append({"role": msg.role, "content": msg.content})
    
    async def generate():
        # 先发送用户消息ID
        yield f"data: {json.dumps({'userMessageId': user_message.id})}\n\n"
        
        full_response = ""
        try:
            print(f"开始流式调用AI API...")
            async for chunk in stream_ai_api(messages, db):
                full_response += chunk
                # 使用 ensure_ascii=False 减少数据量，避免中文转义
                yield f"data: {json.dumps({'content': chunk}, ensure_ascii=False)}\n\n"
                # 增加微小延时，强制刷新缓冲区，并产生更自然的打字机效果
                await asyncio.sleep(0.02)
            
            print(f"AI响应完成，长度: {len(full_response)}")
            
            # 保存完整回复
            assistant_message = AIMessage(
                conversation_id=conversation.id,
                role="assistant",
                content=full_response
            )
            db.add(assistant_message)
            db.commit()
            db.refresh(assistant_message)
            print(f"保存AI消息成功，ID: {assistant_message.id}")
            
            # 更新统计信息
            conversation.message_count += 2
            conversation.updated_at = datetime.utcnow()
            advisor.chat_count += 1
            
            # 记录使用日志（在发送完成信号之前）
            usage_log = AIUsageLog(
                user_id=user_id,
                advisor_id=advisor.id,
                conversation_id=conversation.id
            )
            db.add(usage_log)
            db.commit()
            print(f"记录使用日志成功，今日使用次数应该更新")
            
            # 发送 AI 消息ID和完成信号
            yield f"data: {json.dumps({'assistantMessageId': assistant_message.id})}\n\n"
            
            # 仅在第一轮对话（用户发一句，AI回一句，总数=3）且标题是默认值时生成标题
            # 避免后续对话重复生成标题
            is_default_title = "对话" in conversation.title or conversation.title == "新对话"
            if conversation.message_count == 3 and is_default_title:
                try:
                    print(f"开始生成对话标题...")
                    new_title = await generate_conversation_title(data.message, full_response, db)
                    print(f"标题生成成功: {new_title}")
                    conversation.title = new_title
                    db.commit()
                    # 发送标题更新事件
                    yield f"data: {json.dumps({'titleUpdate': new_title}, ensure_ascii=False)}\n\n"
                except Exception as e:
                    print(f"生成标题失败: {e}")
            
            # 最后发送完成信号
            yield f"data: {json.dumps({'done': True})}\n\n"
            
        except Exception as e:
            error_msg = f"AI调用错误: {str(e)}"
            print(error_msg)
            import traceback
            traceback.print_exc()
            yield f"data: {json.dumps({'error': str(e)})}\n\n"
    
    return StreamingResponse(
        generate(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no", # 禁用 Nginx 缓冲
        }
    )


# ============ 使用统计 API ============

@router.get("/usage")
async def get_usage_stats(
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user)
):
    """获取用户 AI 使用统计"""
    # 今日使用次数（使用UTC时间）
    from datetime import timezone
    now = datetime.now(timezone.utc)
    today_start = datetime.combine(now.date(), datetime.min.time(), tzinfo=timezone.utc)
    today_count = db.query(func.count(AIUsageLog.id)).filter(
        AIUsageLog.user_id == user.id,
        AIUsageLog.created_at >= today_start.replace(tzinfo=None)
    ).scalar()
    
    # 总对话数
    total_conversations = db.query(func.count(AIConversation.id)).filter(
        AIConversation.user_id == user.id
    ).scalar()
    
    # 总消息数
    total_messages = db.query(func.count(AIMessage.id)).join(
        AIConversation, AIMessage.conversation_id == AIConversation.id
    ).filter(AIConversation.user_id == user.id).scalar()
    
    # 每日限额
    daily_limit = 50
    
    return {
        "todayUsage": today_count,
        "dailyLimit": daily_limit,
        "remaining": max(0, daily_limit - today_count) if daily_limit > 0 else -1,
        "totalConversations": total_conversations,
        "totalMessages": total_messages
    }


# ============ AI 调用函数 ============

def get_ai_settings(db: Session):
    """从数据库获取 AI 配置"""
    from app.models.settings import SystemSetting
    
    settings = {}
    ai_keys = ['ai_enabled', 'ai_model', 'ai_api_key', 'ai_api_url', 'ai_daily_limit']
    
    for key in ai_keys:
        setting = db.query(SystemSetting).filter(SystemSetting.key == key).first()
        if setting:
            settings[key] = setting.value
        else:
            # 默认值
            defaults = {
                'ai_enabled': 'true',
                'ai_model': 'deepseek-r1-250528',
                'ai_api_key': '',
                'ai_api_url': 'https://ark.cn-beijing.volces.com/api/v3',
                'ai_daily_limit': '50'
            }
            settings[key] = defaults.get(key, '')
    
    return settings


async def call_ai_api(messages: List[dict], db: Session = None) -> str:
    """调用 AI API（非流式）"""
    try:
        from openai import AsyncOpenAI
        
        # 从系统设置获取配置
        if db:
            settings = get_ai_settings(db)
            api_key = settings.get('ai_api_key', '')
            api_url = settings.get('ai_api_url', 'https://ark.cn-beijing.volces.com/api/v3')
            model = settings.get('ai_model', 'deepseek-r1-250528')
        else:
            api_key = ''
            api_url = 'https://ark.cn-beijing.volces.com/api/v3'
            model = 'deepseek-r1-250528'
        
        if not api_key:
            return generate_mock_response(messages[-1]["content"])
        
        client = AsyncOpenAI(
            api_key=api_key,
            base_url=api_url
        )
        
        response = await client.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=2000,
            temperature=0.7
        )
        
        return response.choices[0].message.content
        
    except ImportError:
        # 如果没有安装 openai 库，返回模拟响应
        return generate_mock_response(messages[-1]["content"])
    except Exception as e:
        raise Exception(f"AI API 调用失败: {str(e)}")


async def stream_ai_api(messages: List[dict], db: Session = None):
    """调用 AI API（流式）"""
    try:
        from openai import AsyncOpenAI
        
        # 从系统设置获取配置
        if db:
            settings = get_ai_settings(db)
            api_key = settings.get('ai_api_key', '')
            api_url = settings.get('ai_api_url', 'https://ark.cn-beijing.volces.com/api/v3')
            model = settings.get('ai_model', 'deepseek-r1-250528')
        else:
            api_key = ''
            api_url = 'https://ark.cn-beijing.volces.com/api/v3'
            model = 'deepseek-r1-250528'
        
        if not api_key:
            # 模拟流式响应
            response = generate_mock_response(messages[-1]["content"])
            for char in response:
                yield char
                import asyncio
                await asyncio.sleep(0.02)
            return
        
        client = AsyncOpenAI(
            api_key=api_key,
            base_url=api_url
        )
        
        stream = await client.chat.completions.create(
            model=model,
            messages=messages,
            max_tokens=2000,
            temperature=0.7,
            stream=True
        )
        
        async for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content
                
    except ImportError:
        # 模拟流式响应
        response = generate_mock_response(messages[-1]["content"])
        for char in response:
            yield char
            import asyncio
            await asyncio.sleep(0.02)
    except Exception as e:
        raise Exception(f"AI API 调用失败: {str(e)}")


def generate_mock_response(user_message: str) -> str:
    """生成模拟回复（用于测试）"""
    responses = {
        "考研": "考研是一个需要系统规划的过程。建议你先确定目标院校和专业，然后制定复习计划。一般来说，英语和政治需要持续积累，专业课要重点突破。你目前的复习进度如何？有什么具体困惑吗？",
        "保研": "保研主要看你的综合排名、科研经历和英语成绩。建议你尽早了解目标院校的夏令营信息，准备好简历和个人陈述。如果有论文或竞赛经历会更有竞争力。你现在是大几呢？",
        "求职": "找工作确实需要提前准备。建议你先梳理自己的技能和经历，针对目标岗位优化简历。多关注校招信息，积极投递和参加面试。实习经历很重要，如果还没有可以先找实习积累经验。",
        "考公": "公务员考试主要考行测和申论。行测需要大量刷题提高速度，申论要多看时政热点和范文。建议你先做几套真题了解自己的水平，然后针对性复习。报考岗位也要仔细研究，选择竞争比合适的。",
        "留学": "留学需要准备的材料包括语言成绩、成绩单、推荐信、个人陈述等。不同国家和学校要求不同，建议你先确定目标，然后针对性准备。GPA和语言成绩是基础，软实力背景提升也很重要。",
        "迷茫": "感到迷茫是很正常的，每个人都会经历这样的阶段。重要的是静下心来想想自己真正想要什么。不妨试着写下你的想法，或者和信任的人聊聊。有时候，迷茫也是成长的一部分。",
        "焦虑": "焦虑的时候，可以试试深呼吸或者做一些放松的活动。不要总是和别人比较，每个人都有自己的节奏。把大目标分解成小目标，一步步来，你会发现其实自己可以做到很多。",
    }
    
    for keyword, response in responses.items():
        if keyword in user_message:
            return response
    
    return f"感谢你的分享！我理解你现在的想法。关于你提到的问题，我想多了解一些：\n\n1. 你目前的具体情况是怎样的？\n2. 你最担心或困扰的是什么？\n3. 你希望达到什么样的目标？\n\n告诉我更多细节，我可以给你更有针对性的建议。"


async def generate_conversation_title(user_message: str, ai_response: str, db: Session) -> str:
    """根据对话内容生成简短标题"""
    try:
        from openai import AsyncOpenAI
        
        settings = get_ai_settings(db)
        api_key = settings.get('ai_api_key', '')
        api_url = settings.get('ai_api_url', 'https://ark.cn-beijing.volces.com/api/v3')
        model = settings.get('ai_model', 'deepseek-r1-250528')
        
        if not api_key:
            # 没有 API key，从用户消息生成简单标题
            return generate_simple_title(user_message)
        
        client = AsyncOpenAI(
            api_key=api_key,
            base_url=api_url
        )
        
        # 使用 AI 生成标题
        response = await client.chat.completions.create(
            model=model,
            messages=[
                {
                    "role": "system", 
                    "content": "你是一个标题生成助手。请根据用户的问题生成一个简短的对话标题（不超过15个字），标题要准确概括用户的问题主题。只输出标题，不要加任何标点符号和额外解释。"
                },
                {
                    "role": "user",
                    "content": f"用户问题：{user_message[:200]}"
                }
            ],
            max_tokens=50,
            temperature=0.3
        )
        
        title = response.choices[0].message.content.strip()
        # 清理标题，移除可能的引号和多余符号
        title = title.strip('"\'「」【】')
        # 限制长度
        if len(title) > 20:
            title = title[:20] + "..."
        return title if title else generate_simple_title(user_message)
        
    except Exception as e:
        print(f"生成标题失败: {e}")
        return generate_simple_title(user_message)


def generate_simple_title(user_message: str) -> str:
    """根据用户消息生成简单标题（备用方案）"""
    # 移除换行和多余空格
    message = user_message.replace('\n', ' ').strip()
    
    # 关键词匹配
    keywords = {
        '考研': '考研咨询',
        '保研': '保研咨询', 
        '求职': '求职咨询',
        '面试': '面试准备',
        '实习': '实习咨询',
        '考公': '公考咨询',
        '留学': '留学咨询',
        '绩点': '绩点问题',
        '迷茫': '人生规划',
        '焦虑': '情绪疏导',
        '简历': '简历优化',
        '论文': '论文问题',
        '英语': '英语学习',
        '规划': '学业规划',
    }
    
    for keyword, title in keywords.items():
        if keyword in message:
            return title
    
    # 截取前15个字符作为标题
    if len(message) <= 15:
        return message
    return message[:15] + "..."

