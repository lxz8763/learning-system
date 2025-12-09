"""
用户数据模型
"""
from datetime import datetime, date
from sqlalchemy import Column, Integer, String, DateTime, Boolean, Date, Text
from sqlalchemy.orm import relationship

from app.core.database import Base


class User(Base):
    """用户表"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String(50), unique=True, index=True, nullable=False)
    email = Column(String(100), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    nickname = Column(String(50), nullable=True)
    avatar = Column(String(255), nullable=True)
    
    # 个人信息
    gender = Column(String(10), nullable=True)  # male, female, other
    birthday = Column(Date, nullable=True)
    phone = Column(String(20), nullable=True)
    school = Column(String(100), nullable=True)  # 学校
    major = Column(String(100), nullable=True)   # 专业
    grade = Column(String(20), nullable=True)    # 年级
    bio = Column(Text, nullable=True)            # 个人简介
    
    # 学习目标
    study_goal = Column(String(50), nullable=True)  # 考研, 保研, 就业, 考公, 其他
    target_school = Column(String(100), nullable=True)  # 目标院校
    
    # 学习相关统计
    streak_days = Column(Integer, default=0)  # 连续学习天数
    total_study_time = Column(Integer, default=0)  # 总学习时间（分钟）
    last_study_date = Column(Date, nullable=True)  # 最后学习日期
    
    # 状态
    is_active = Column(Boolean, default=True)
    is_admin = Column(Boolean, default=False)
    
    # 时间戳
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_login = Column(DateTime, nullable=True)
    
    # 关联关系 - 游戏模块
    game_records = relationship("GameRecord", back_populates="user")
    
    # 关联关系 - 社区模块
    posts = relationship("Post", back_populates="user")
    comments = relationship("Comment", back_populates="user")
    post_likes = relationship("PostLike", back_populates="user")
    post_favorites = relationship("PostFavorite", back_populates="user")
    points = relationship("UserPoint", back_populates="user")
    achievements = relationship("UserAchievement", back_populates="user")
    game_stats = relationship("GameStats", back_populates="user")
