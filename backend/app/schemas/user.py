"""
用户相关 Pydantic Schema
"""
from datetime import datetime, date
from typing import Optional
from pydantic import BaseModel, EmailStr


class UserBase(BaseModel):
    """用户基础 Schema"""
    username: str
    email: EmailStr


class UserCreate(UserBase):
    """用户创建 Schema"""
    password: str


class UserUpdate(BaseModel):
    """用户更新 Schema"""
    nickname: Optional[str] = None
    avatar: Optional[str] = None
    gender: Optional[str] = None
    birthday: Optional[date] = None
    phone: Optional[str] = None
    school: Optional[str] = None
    major: Optional[str] = None
    grade: Optional[str] = None
    bio: Optional[str] = None
    study_goal: Optional[str] = None
    target_school: Optional[str] = None


class PasswordChange(BaseModel):
    """修改密码 Schema"""
    old_password: str
    new_password: str


class UserResponse(UserBase):
    """用户响应 Schema"""
    id: int
    nickname: Optional[str] = None
    avatar: Optional[str] = None
    gender: Optional[str] = None
    birthday: Optional[date] = None
    phone: Optional[str] = None
    school: Optional[str] = None
    major: Optional[str] = None
    grade: Optional[str] = None
    bio: Optional[str] = None
    study_goal: Optional[str] = None
    target_school: Optional[str] = None
    streak_days: int = 0
    total_study_time: int = 0
    is_active: bool = True
    is_admin: bool = False
    created_at: datetime
    
    class Config:
        from_attributes = True


class UserStats(BaseModel):
    """用户学习统计 Schema"""
    total_words: int = 0
    mastered_words: int = 0
    learning_words: int = 0
    total_notes: int = 0
    total_study_days: int = 0
    streak_days: int = 0
    total_study_time: int = 0
    accuracy_rate: float = 0.0
    words_today: int = 0
    review_today: int = 0


class Token(BaseModel):
    """JWT Token Schema"""
    access_token: str
    token_type: str = "bearer"


class TokenData(BaseModel):
    """Token 数据 Schema"""
    user_id: Optional[int] = None
