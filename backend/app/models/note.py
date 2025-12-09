"""
笔记数据模型
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Text

from app.core.database import Base


class Note(Base):
    """学习笔记表"""
    __tablename__ = "notes"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    course_name = Column(String(100), nullable=False, index=True)  # 课程名称
    chapter = Column(String(100), nullable=True)  # 章节
    title = Column(String(200), nullable=False)  # 笔记标题
    content = Column(Text, nullable=False)  # 笔记内容
    keywords = Column(String(500), nullable=True)  # 关键词，逗号分隔
    
    # AI 生成的内容
    ai_summary = Column(Text, nullable=True)  # AI 总结
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ReviewPlan(Base):
    """复习计划表"""
    __tablename__ = "review_plans"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    
    course_name = Column(String(100), nullable=False)
    exam_date = Column(DateTime, nullable=False)  # 考试日期
    plan_content = Column(Text, nullable=True)  # AI 生成的复习计划
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
