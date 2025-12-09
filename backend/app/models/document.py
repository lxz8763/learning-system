"""
资料助手相关模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, JSON
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class UserDocument(Base):
    """用户上传的文档"""
    __tablename__ = "user_documents"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    # 文件信息
    filename = Column(String(255), nullable=False)  # 原始文件名
    file_path = Column(String(500), nullable=False)  # 存储路径
    file_type = Column(String(50), nullable=False)  # 文件类型: pdf, pptx, docx, txt
    file_size = Column(Integer, default=0)  # 文件大小（字节）
    
    # 解析状态
    status = Column(String(50), default="pending")  # pending, processing, completed, failed
    error_message = Column(Text, nullable=True)  # 错误信息
    
    # 解析结果
    content = Column(Text, nullable=True)  # 提取的文本内容
    page_count = Column(Integer, default=0)  # 页数（PDF/PPT）
    word_count = Column(Integer, default=0)  # 字数
    
    # AI 处理结果
    summary = Column(Text, nullable=True)  # AI 生成的摘要
    key_points = Column(JSON, nullable=True)  # AI 提取的重点 [{title, content}]
    generated_note_id = Column(Integer, ForeignKey("notes.id"), nullable=True)  # 生成的笔记ID
    
    # 元信息
    title = Column(String(255), nullable=True)  # 文档标题（可能从文件中提取）
    subject = Column(String(100), nullable=True)  # 学科分类
    tags = Column(JSON, nullable=True)  # 标签
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_deleted = Column(Boolean, default=False)
    
    # 关系
    conversations = relationship("DocumentConversation", back_populates="document")


class DocumentConversation(Base):
    """文档问答对话"""
    __tablename__ = "document_conversations"
    
    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("user_documents.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    
    # 对话内容
    question = Column(Text, nullable=False)  # 用户问题
    answer = Column(Text, nullable=True)  # AI 回答
    
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关系
    document = relationship("UserDocument", back_populates="conversations")
