"""
英语学习相关数据模型
"""
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, JSON, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime

from app.core.database import Base


class ListeningMaterial(Base):
    """听力材料表"""
    __tablename__ = "listening_materials"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, comment="标题")
    level = Column(String(20), default="intermediate", comment="难度: beginner/intermediate/advanced")
    category = Column(String(50), default="daily", comment="分类: daily/news/academic/business")
    duration = Column(Integer, default=60, comment="时长(秒)")
    audio_url = Column(String(500), nullable=True, comment="音频URL")
    transcript = Column(Text, nullable=False, comment="原文内容")
    translation = Column(Text, nullable=True, comment="中文翻译")
    questions = Column(JSON, nullable=True, comment="练习题(JSON)")
    is_active = Column(Boolean, default=True, comment="是否启用")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class ReadingArticle(Base):
    """阅读文章表"""
    __tablename__ = "reading_articles"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, comment="标题")
    level = Column(String(20), default="intermediate", comment="难度")
    category = Column(String(50), default="technology", comment="分类: technology/culture/business/science/lifestyle")
    content = Column(Text, nullable=False, comment="文章内容")
    translation = Column(Text, nullable=True, comment="中文翻译")
    word_count = Column(Integer, default=0, comment="字数")
    questions = Column(JSON, nullable=True, comment="阅读理解题(JSON)")
    is_active = Column(Boolean, default=True, comment="是否启用")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


class SpeakingScenario(Base):
    """口语场景表"""
    __tablename__ = "speaking_scenarios"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, comment="场景名称")
    icon = Column(String(20), default="🎤", comment="图标")
    description = Column(Text, nullable=True, comment="场景描述")
    level = Column(String(20), default="intermediate", comment="难度")
    is_active = Column(Boolean, default=True, comment="是否启用")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关联句子
    sentences = relationship("SpeakingSentence", back_populates="scenario", cascade="all, delete-orphan")


class SpeakingSentence(Base):
    """口语练习句子表"""
    __tablename__ = "speaking_sentences"
    
    id = Column(Integer, primary_key=True, index=True)
    scenario_id = Column(Integer, ForeignKey("speaking_scenarios.id"), nullable=False)
    english_text = Column(Text, nullable=False, comment="英文句子")
    chinese_text = Column(Text, nullable=False, comment="中文翻译")
    phonetic = Column(String(500), nullable=True, comment="音标")
    audio_url = Column(String(500), nullable=True, comment="音频URL")
    level = Column(String(20), default="intermediate", comment="难度")
    order_num = Column(Integer, default=0, comment="排序")
    is_active = Column(Boolean, default=True, comment="是否启用")
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # 关联场景
    scenario = relationship("SpeakingScenario", back_populates="sentences")


class UserPracticeRecord(Base):
    """用户练习记录表"""
    __tablename__ = "user_practice_records"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    practice_type = Column(String(20), nullable=False, comment="练习类型: listening/reading/speaking")
    material_id = Column(Integer, nullable=False, comment="材料ID")
    score = Column(Integer, default=0, comment="得分")
    duration = Column(Integer, default=0, comment="练习时长(秒)")
    details = Column(JSON, nullable=True, comment="练习详情")
    created_at = Column(DateTime, default=datetime.utcnow)
