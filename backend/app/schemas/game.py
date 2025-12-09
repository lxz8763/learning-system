from pydantic import BaseModel, Field
from typing import Optional, List, Any
from datetime import datetime


# ===== 游戏 Schemas =====
class GameBase(BaseModel):
    name: str
    slug: str
    category: str
    description: Optional[str] = None
    icon: str = '🎮'
    difficulty: int = 1
    sort_order: int = 0


class GameCreate(GameBase):
    pass


class GameResponse(GameBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


# ===== 游戏记录 Schemas =====
class GameRecordCreate(BaseModel):
    score: int
    level_reached: int = 1
    time_spent: Optional[int] = None
    game_data: Optional[dict] = None


class GameRecordResponse(BaseModel):
    id: int
    user_id: int
    game_id: int
    score: int
    level_reached: int
    time_spent: Optional[int]
    game_data: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True


# ===== 游戏统计 Schemas =====
class GameStatsResponse(BaseModel):
    id: int
    user_id: int
    game_id: int
    total_plays: int
    best_score: int
    total_time: int
    avg_score: float
    last_played_at: Optional[datetime]
    updated_at: datetime

    class Config:
        from_attributes = True


# ===== 成就 Schemas =====
class AchievementBase(BaseModel):
    name: str
    slug: str
    description: Optional[str] = None
    icon: str = '🏆'
    condition_type: str
    condition_value: int
    game_id: Optional[int] = None
    sort_order: int = 0


class AchievementResponse(AchievementBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


class UserAchievementResponse(BaseModel):
    id: int
    achievement_id: int
    unlocked_at: datetime
    achievement: AchievementResponse

    class Config:
        from_attributes = True


# ===== 组合响应 =====
class GameWithStats(GameResponse):
    """游戏信息+用户统计"""
    user_stats: Optional[GameStatsResponse] = None


class GameListResponse(BaseModel):
    """游戏列表响应"""
    total: int
    games: List[GameWithStats]


class UserGameDashboard(BaseModel):
    """用户游戏仪表板"""
    total_games_played: int
    total_play_time: int  # 秒
    unlocked_achievements: int
    favorite_category: Optional[str] = None
    recent_records: List[GameRecordResponse]
    top_games: List[GameStatsResponse]
