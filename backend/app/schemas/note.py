"""
笔记相关 Pydantic Schema
"""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel


class NoteBase(BaseModel):
    """笔记基础 Schema"""
    course_name: str
    chapter: Optional[str] = None
    title: str
    content: str
    keywords: Optional[str] = None


class NoteCreate(NoteBase):
    """创建笔记 Schema"""
    pass


class NoteUpdate(BaseModel):
    """更新笔记 Schema"""
    course_name: Optional[str] = None
    chapter: Optional[str] = None
    title: Optional[str] = None
    content: Optional[str] = None
    keywords: Optional[str] = None


class NoteResponse(NoteBase):
    """笔记响应 Schema"""
    id: int
    user_id: int
    ai_summary: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class ReviewPlanCreate(BaseModel):
    """创建复习计划 Schema"""
    course_name: str
    exam_date: datetime


class ReviewPlanResponse(BaseModel):
    """复习计划响应 Schema"""
    id: int
    course_name: str
    exam_date: datetime
    plan_content: Optional[str] = None
    created_at: datetime
    
    class Config:
        from_attributes = True
