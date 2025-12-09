"""
AI 学习顾问相关数据模型
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey, Text

from app.core.database import Base


class AIAdvisor(Base):
    """AI 顾问角色表"""
    __tablename__ = "ai_advisors"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 基本信息
    name = Column(String(50), nullable=False)  # 角色名称
    avatar = Column(String(50), default='🤖')  # 角色头像（emoji或图片URL）
    description = Column(String(200), nullable=False)  # 角色简介
    category = Column(String(50), default='general')  # 分类：education, career, life, emotion
    
    # AI 配置
    system_prompt = Column(Text, nullable=False)  # 系统提示词
    greeting = Column(Text, nullable=False)  # 开场白
    suggested_questions = Column(Text, nullable=True)  # 推荐问题（JSON数组）
    
    # 状态
    is_active = Column(Boolean, default=True)  # 是否启用
    sort_order = Column(Integer, default=0)  # 排序顺序
    
    # 统计
    chat_count = Column(Integer, default=0)  # 总对话次数
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class AIConversation(Base):
    """AI 对话会话表"""
    __tablename__ = "ai_conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    advisor_id = Column(Integer, ForeignKey("ai_advisors.id"), nullable=False, index=True)
    
    # 会话信息
    title = Column(String(100), default='新对话')  # 会话标题
    
    # 状态
    is_archived = Column(Boolean, default=False)  # 是否归档
    is_pinned = Column(Boolean, default=False)  # 是否置顶
    
    # 统计
    message_count = Column(Integer, default=0)  # 消息数量
    total_tokens = Column(Integer, default=0)  # 消耗的 token 数
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class AIMessage(Base):
    """AI 对话消息表"""
    __tablename__ = "ai_messages"
    
    id = Column(Integer, primary_key=True, index=True)
    conversation_id = Column(Integer, ForeignKey("ai_conversations.id", ondelete="CASCADE"), nullable=False, index=True)
    
    # 消息内容
    role = Column(String(20), nullable=False)  # user / assistant / system
    content = Column(Text, nullable=False)  # 消息内容
    
    # Token 统计
    tokens_used = Column(Integer, default=0)  # 该消息消耗的 token
    
    # 状态
    is_error = Column(Boolean, default=False)  # 是否为错误消息
    
    created_at = Column(DateTime, default=datetime.utcnow)


class AIUsageLog(Base):
    """AI 使用日志表（用于限额统计）"""
    __tablename__ = "ai_usage_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # 使用信息
    advisor_id = Column(Integer, ForeignKey("ai_advisors.id"), nullable=True)
    conversation_id = Column(Integer, ForeignKey("ai_conversations.id"), nullable=True)
    
    # 统计
    tokens_input = Column(Integer, default=0)  # 输入 token
    tokens_output = Column(Integer, default=0)  # 输出 token
    
    # 时间
    created_at = Column(DateTime, default=datetime.utcnow)
