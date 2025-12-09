"""
单词相关 Pydantic Schema
"""
from datetime import date
from typing import Optional
from pydantic import BaseModel


class WordBase(BaseModel):
    """单词基础 Schema"""
    word: str
    uk_phonetic: Optional[str] = None
    us_phonetic: Optional[str] = None
    definition: Optional[str] = None
    definition_cn: Optional[str] = None
    example_sentence: Optional[str] = None
    example_translation: Optional[str] = None
    book_id: Optional[str] = None
    book_name: Optional[str] = None
    difficulty: int = 1
    tags: Optional[str] = None


class WordCreate(WordBase):
    """创建单词 Schema"""
    pass


class WordResponse(WordBase):
    """单词响应 Schema"""
    id: int
    word_rank: Optional[int] = None
    phrases: Optional[str] = None
    synonyms: Optional[str] = None
    
    class Config:
        from_attributes = True


class WordReviewRequest(BaseModel):
    """单词复习请求 Schema"""
    word_id: int
    quality: int  # 回答质量 0-5 (0-2 错误，3-5 正确，分数越高越好)


class WordReviewResponse(BaseModel):
    """单词复习响应 Schema"""
    success: bool
    next_review_date: date
    interval: int  # 下次复习间隔（天）


class UserWordRecordResponse(BaseModel):
    """用户单词学习记录响应 Schema"""
    id: int
    word_id: int
    repetitions: int
    ease_factor: float
    interval: int
    next_review_date: date
    review_count: int
    wrong_count: int
    
    class Config:
        from_attributes = True
