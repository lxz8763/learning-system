"""
单词相关数据模型
"""
from datetime import datetime, date
from sqlalchemy import Column, Integer, String, DateTime, Date, Float, ForeignKey, Text
from sqlalchemy.orm import relationship

from app.core.database import Base


class Word(Base):
    """单词表"""
    __tablename__ = "words"
    
    id = Column(Integer, primary_key=True, index=True)
    word = Column(String(100), index=True, nullable=False)
    
    # 音标
    uk_phonetic = Column(String(100), nullable=True)  # 英式音标
    us_phonetic = Column(String(100), nullable=True)  # 美式音标
    
    # 释义
    definition = Column(Text, nullable=True)  # 英文释义
    definition_cn = Column(Text, nullable=True)  # 中文释义
    
    # 例句
    example_sentence = Column(Text, nullable=True)  # 例句
    example_translation = Column(Text, nullable=True)  # 例句翻译
    
    # 词库信息
    book_id = Column(String(50), index=True, nullable=True)  # 词库ID (CET4luan_1)
    book_name = Column(String(100), nullable=True)  # 词库名称 (四级真题核心词)
    word_rank = Column(Integer, default=0)  # 在词库中的序号
    
    # 扩展信息
    difficulty = Column(Integer, default=1)  # 难度等级 1-5
    tags = Column(String(200), nullable=True)  # 标签 (CET4,四级,核心词)
    phrases = Column(Text, nullable=True)  # 短语
    synonyms = Column(String(500), nullable=True)  # 同义词
    
    created_at = Column(DateTime, default=datetime.utcnow)


class UserWordRecord(Base):
    """用户单词学习记录表（SM2算法核心数据）"""
    __tablename__ = "user_word_records"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    word_id = Column(Integer, ForeignKey("words.id"), nullable=False, index=True)
    
    # SM2 算法参数
    repetitions = Column(Integer, default=0)  # 重复次数
    ease_factor = Column(Float, default=2.5)  # 难度因子
    interval = Column(Integer, default=0)  # 复习间隔（天）
    next_review_date = Column(Date, default=date.today)  # 下次复习日期
    
    # 统计
    review_count = Column(Integer, default=0)  # 总复习次数
    wrong_count = Column(Integer, default=0)  # 错误次数
    
    # 时间戳
    first_learned_at = Column(DateTime, default=datetime.utcnow)
    last_reviewed_at = Column(DateTime, nullable=True)
    
    # 唯一约束
    __table_args__ = (
        {'sqlite_autoincrement': True},
    )
