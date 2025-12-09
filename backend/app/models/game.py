from sqlalchemy import Column, Integer, String, Boolean, Text, DateTime, ForeignKey, Float, UniqueConstraint
from sqlalchemy.orm import relationship
from datetime import datetime
from app.core.database import Base


class Game(Base):
    """游戏模型"""
    __tablename__ = "games"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    slug = Column(String(50), unique=True, nullable=False, index=True)
    category = Column(String(20), nullable=False)  # memory, attention, logic, relax
    description = Column(Text)
    icon = Column(String(10), default='🎮')
    difficulty = Column(Integer, default=1)
    sort_order = Column(Integer, default=0)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关联
    records = relationship("GameRecord", back_populates="game")
    stats = relationship("GameStats", back_populates="game")


class GameRecord(Base):
    """游戏记录模型"""
    __tablename__ = "game_records"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False)
    score = Column(Integer, nullable=False)
    level_reached = Column(Integer, default=1)
    time_spent = Column(Integer)  # 秒
    game_data = Column(Text)  # JSON格式
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    # 关联
    user = relationship("User", back_populates="game_records")
    game = relationship("Game", back_populates="records")


class GameAchievement(Base):
    """游戏成就模型"""
    __tablename__ = "game_achievements"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False)
    slug = Column(String(50), unique=True, nullable=False)
    description = Column(Text)
    icon = Column(String(10), default='🏆')
    condition_type = Column(String(20), nullable=False)  # score, play_count, consecutive_days
    condition_value = Column(Integer, nullable=False)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=True)
    sort_order = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    # 关联
    user_achievements = relationship("UserAchievement", back_populates="achievement")


class UserAchievement(Base):
    """用户成就模型"""
    __tablename__ = "user_achievements"
    __table_args__ = (UniqueConstraint('user_id', 'achievement_id', name='uq_user_achievement'),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    achievement_id = Column(Integer, ForeignKey("game_achievements.id"), nullable=False)
    unlocked_at = Column(DateTime, default=datetime.utcnow)

    # 关联
    user = relationship("User", back_populates="achievements")
    achievement = relationship("GameAchievement", back_populates="user_achievements")


class GameStats(Base):
    """游戏统计模型"""
    __tablename__ = "game_stats"
    __table_args__ = (UniqueConstraint('user_id', 'game_id', name='uq_user_game_stats'),)

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    game_id = Column(Integer, ForeignKey("games.id"), nullable=False)
    total_plays = Column(Integer, default=0)
    best_score = Column(Integer, default=0)
    total_time = Column(Integer, default=0)  # 总时长（秒）
    avg_score = Column(Float, default=0.0)
    last_played_at = Column(DateTime)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # 关联
    user = relationship("User", back_populates="game_stats")
    game = relationship("Game", back_populates="stats")
