"""
学习相关 Pydantic Schema
"""
from datetime import date, datetime
from typing import Optional
from pydantic import BaseModel


# ==================== 每日任务 ====================

class DailyTaskBase(BaseModel):
    """每日任务基础 Schema"""
    planned_words: int = 20
    planned_review: int = 10


class DailyTaskCreate(BaseModel):
    """每日任务更新 Schema"""
    completed_words: Optional[int] = None
    completed_review: Optional[int] = None
    study_duration: Optional[int] = None


class DailyTaskResponse(DailyTaskBase):
    """每日任务响应 Schema"""
    id: int
    user_id: int
    date: date
    completed_words: int
    completed_review: int
    study_duration: int
    is_checked_in: bool
    
    class Config:
        from_attributes = True


# ==================== 待办事项 ====================

class TodoItemBase(BaseModel):
    """待办事项基础 Schema"""
    content: str
    priority: int = 0
    todo_type: str = 'daily'  # daily, weekly, monthly, yearly
    due_date: Optional[date] = None


class TodoItemCreate(TodoItemBase):
    """创建待办事项 Schema"""
    pass


class TodoItemUpdate(BaseModel):
    """更新待办事项 Schema"""
    content: Optional[str] = None
    is_completed: Optional[bool] = None
    priority: Optional[int] = None
    todo_type: Optional[str] = None
    due_date: Optional[date] = None


class TodoItemResponse(TodoItemBase):
    """待办事项响应 Schema"""
    id: int
    user_id: int
    date: date
    is_completed: bool
    created_at: datetime
    completed_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


# ==================== 学习笔记 ====================

class NoteBase(BaseModel):
    """笔记基础 Schema"""
    title: str
    content: str
    word_id: Optional[int] = None
    tags: Optional[str] = None
    category: str = 'general'


class NoteCreate(NoteBase):
    """创建笔记 Schema"""
    pass


class NoteUpdate(BaseModel):
    """更新笔记 Schema"""
    title: Optional[str] = None
    content: Optional[str] = None
    word_id: Optional[int] = None
    tags: Optional[str] = None
    category: Optional[str] = None
    is_starred: Optional[bool] = None


class NoteResponse(NoteBase):
    """笔记响应 Schema"""
    id: int
    user_id: int
    is_starred: bool
    ai_summary: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    tag_list: list = []  # 标签列表
    
    class Config:
        from_attributes = True


class AIAssistRequest(BaseModel):
    """AI助手请求 Schema"""
    content: str  # 用户输入的内容/问题
    context: Optional[str] = None  # 上下文（如当前笔记内容）
    action: str = 'explain'  # explain(解释), summarize(总结), expand(扩展), correct(纠错)


# ==================== 笔记类别 ====================

class NoteCategoryBase(BaseModel):
    """笔记类别基础 Schema"""
    name: str
    icon: str = '📁'
    color: str = '#409eff'
    sort_order: int = 0
    is_visible: bool = True


class NoteCategoryCreate(NoteCategoryBase):
    """创建笔记类别 Schema"""
    pass


class NoteCategoryUpdate(BaseModel):
    """更新笔记类别 Schema"""
    name: Optional[str] = None
    icon: Optional[str] = None
    color: Optional[str] = None
    sort_order: Optional[int] = None
    is_visible: Optional[bool] = None


class NoteCategoryResponse(NoteCategoryBase):
    """笔记类别响应 Schema"""
    id: int
    user_id: int
    note_count: int = 0  # 该类别下的笔记数量
    created_at: datetime
    
    class Config:
        from_attributes = True


# ==================== 笔记标签 ====================

class NoteTagBase(BaseModel):
    """笔记标签基础 Schema"""
    name: str
    color: str = '#909399'


class NoteTagCreate(NoteTagBase):
    """创建笔记标签 Schema"""
    pass


class NoteTagUpdate(BaseModel):
    """更新笔记标签 Schema"""
    name: Optional[str] = None
    color: Optional[str] = None


class NoteTagResponse(NoteTagBase):
    """笔记标签响应 Schema"""
    id: int
    user_id: int
    note_count: int = 0  # 使用该标签的笔记数量
    created_at: datetime
    
    class Config:
        from_attributes = True
