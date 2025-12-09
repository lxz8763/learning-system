"""
游戏 API
"""
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, and_
from typing import List, Optional
from datetime import datetime, timedelta
import json

from app.core.database import get_db
from app.services.auth_service import get_current_user
from app.models.user import User
from app.models.game import Game, GameRecord, GameStats, GameAchievement, UserAchievement
from app.schemas.game import (
    GameResponse, GameWithStats, GameListResponse,
    GameRecordCreate, GameRecordResponse,
    GameStatsResponse, AchievementResponse, UserAchievementResponse,
    UserGameDashboard
)

router = APIRouter()


@router.get("/games", response_model=GameListResponse)
def get_games(
    category: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取游戏列表"""
    query = db.query(Game).filter(Game.is_active == True)
    
    if category:
        query = query.filter(Game.category == category)
    
    games = query.order_by(Game.sort_order).all()
    
    # 获取用户的游戏统计
    games_with_stats = []
    for game in games:
        stats = db.query(GameStats).filter(
            GameStats.user_id == current_user.id,
            GameStats.game_id == game.id
        ).first()
        
        game_dict = {
            "id": game.id,
            "name": game.name,
            "slug": game.slug,
            "category": game.category,
            "description": game.description,
            "icon": game.icon,
            "difficulty": game.difficulty,
            "sort_order": game.sort_order,
            "is_active": game.is_active,
            "created_at": game.created_at,
            "user_stats": stats
        }
        games_with_stats.append(game_dict)
    
    return {"total": len(games_with_stats), "games": games_with_stats}


@router.get("/games/{game_id}", response_model=GameResponse)
def get_game(
    game_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取游戏详情"""
    game = db.query(Game).filter(Game.id == game_id, Game.is_active == True).first()
    if not game:
        raise HTTPException(status_code=404, detail="游戏不存在")
    return game


@router.post("/games/{game_id}/records", response_model=GameRecordResponse)
def create_game_record(
    game_id: int,
    record: GameRecordCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """提交游戏记录"""
    # 验证游戏存在
    game = db.query(Game).filter(Game.id == game_id).first()
    if not game:
        raise HTTPException(status_code=404, detail="游戏不存在")
    
    # 创建游戏记录
    game_data_json = json.dumps(record.game_data) if record.game_data else None
    db_record = GameRecord(
        user_id=current_user.id,
        game_id=game_id,
        score=record.score,
        level_reached=record.level_reached,
        time_spent=record.time_spent,
        game_data=game_data_json
    )
    db.add(db_record)
    
    # 更新或创建游戏统计
    stats = db.query(GameStats).filter(
        GameStats.user_id == current_user.id,
        GameStats.game_id == game_id
    ).first()
    
    if stats:
        stats.total_plays += 1
        stats.total_time += record.time_spent or 0
        if record.score > stats.best_score:
            stats.best_score = record.score
        # 计算平均分
        all_scores = db.query(GameRecord.score).filter(
            GameRecord.user_id == current_user.id,
            GameRecord.game_id == game_id
        ).all()
        stats.avg_score = sum(s[0] for s in all_scores) / len(all_scores) if all_scores else 0
        stats.last_played_at = datetime.utcnow()
        stats.updated_at = datetime.utcnow()
    else:
        stats = GameStats(
            user_id=current_user.id,
            game_id=game_id,
            total_plays=1,
            best_score=record.score,
            total_time=record.time_spent or 0,
            avg_score=record.score,
            last_played_at=datetime.utcnow()
        )
        db.add(stats)
    
    db.commit()
    db.refresh(db_record)
    
    # 检查成就解锁
    check_achievements(db, current_user.id, game_id, record.score, stats.total_plays)
    
    return db_record


@router.get("/records", response_model=List[GameRecordResponse])
def get_my_records(
    game_id: Optional[int] = None,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取我的游戏记录"""
    query = db.query(GameRecord).filter(GameRecord.user_id == current_user.id)
    
    if game_id:
        query = query.filter(GameRecord.game_id == game_id)
    
    records = query.order_by(desc(GameRecord.created_at)).limit(limit).all()
    return records


@router.get("/stats", response_model=List[GameStatsResponse])
def get_my_stats(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取我的游戏统计"""
    stats = db.query(GameStats).filter(
        GameStats.user_id == current_user.id
    ).order_by(desc(GameStats.total_plays)).all()
    return stats


@router.get("/dashboard", response_model=UserGameDashboard)
def get_dashboard(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户游戏仪表板"""
    # 总游戏次数
    total_games_played = db.query(func.sum(GameStats.total_plays)).filter(
        GameStats.user_id == current_user.id
    ).scalar() or 0
    
    # 总游戏时长
    total_play_time = db.query(func.sum(GameStats.total_time)).filter(
        GameStats.user_id == current_user.id
    ).scalar() or 0
    
    # 解锁成就数
    unlocked_achievements = db.query(func.count(UserAchievement.id)).filter(
        UserAchievement.user_id == current_user.id
    ).scalar() or 0
    
    # 最喜欢的分类（玩得最多的）
    favorite_category = db.query(
        Game.category,
        func.sum(GameStats.total_plays).label('plays')
    ).join(GameStats).filter(
        GameStats.user_id == current_user.id
    ).group_by(Game.category).order_by(desc('plays')).first()
    
    favorite_category = favorite_category[0] if favorite_category else None
    
    # 最近10条记录
    recent_records = db.query(GameRecord).filter(
        GameRecord.user_id == current_user.id
    ).order_by(desc(GameRecord.created_at)).limit(10).all()
    
    # Top 5 游戏
    top_games = db.query(GameStats).filter(
        GameStats.user_id == current_user.id
    ).order_by(desc(GameStats.total_plays)).limit(5).all()
    
    return {
        "total_games_played": total_games_played,
        "total_play_time": total_play_time,
        "unlocked_achievements": unlocked_achievements,
        "favorite_category": favorite_category,
        "recent_records": recent_records,
        "top_games": top_games
    }


@router.get("/achievements", response_model=List[AchievementResponse])
def get_achievements(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取所有成就"""
    achievements = db.query(GameAchievement).order_by(GameAchievement.sort_order).all()
    return achievements


@router.get("/my-achievements", response_model=List[UserAchievementResponse])
def get_my_achievements(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取我的成就"""
    user_achievements = db.query(UserAchievement).filter(
        UserAchievement.user_id == current_user.id
    ).order_by(desc(UserAchievement.unlocked_at)).all()
    return user_achievements


@router.get("/leaderboard/{game_id}")
def get_leaderboard(
    game_id: int,
    limit: int = 20,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取游戏排行榜 - 返回最高分记录"""
    # 子查询：找出每个用户的最高分记录ID
    subquery = db.query(
        GameRecord.user_id,
        func.max(GameRecord.score).label('max_score')
    ).filter(
        GameRecord.game_id == game_id
    ).group_by(GameRecord.user_id).subquery()
    
    # 获取完整的最高分记录
    leaderboard = db.query(GameRecord).join(
        subquery,
        and_(
            GameRecord.user_id == subquery.c.user_id,
            GameRecord.score == subquery.c.max_score
        )
    ).filter(
        GameRecord.game_id == game_id
    ).order_by(desc(GameRecord.score)).limit(limit).all()
    
    return [
        {
            "id": record.id,
            "score": record.score,
            "level_reached": record.level_reached,
            "time_spent": record.time_spent,
            "created_at": record.created_at,
            "user": {
                "id": record.user.id,
                "username": record.user.username,
                "avatar": record.user.avatar
            },
            "is_current_user": record.user_id == current_user.id
        }
        for record in leaderboard
    ]


def check_achievements(db: Session, user_id: int, game_id: int, score: int, play_count: int):
    """检查成就解锁"""
    # 获取该游戏的成就
    achievements = db.query(GameAchievement).filter(
        (GameAchievement.game_id == game_id) | (GameAchievement.game_id == None)
    ).all()
    
    for achievement in achievements:
        # 检查是否已解锁
        existing = db.query(UserAchievement).filter(
            UserAchievement.user_id == user_id,
            UserAchievement.achievement_id == achievement.id
        ).first()
        
        if existing:
            continue
        
        # 检查解锁条件
        should_unlock = False
        
        if achievement.condition_type == "score" and score >= achievement.condition_value:
            should_unlock = True
        elif achievement.condition_type == "play_count":
            total_plays = db.query(func.sum(GameStats.total_plays)).filter(
                GameStats.user_id == user_id
            ).scalar() or 0
            if total_plays >= achievement.condition_value:
                should_unlock = True
        elif achievement.condition_type == "consecutive_days":
            # 计算连续游戏天数
            recent_days = db.query(func.date(GameRecord.created_at)).filter(
                GameRecord.user_id == user_id
            ).distinct().order_by(desc(func.date(GameRecord.created_at))).limit(30).all()
            
            consecutive = 1
            for i in range(len(recent_days) - 1):
                diff = (recent_days[i][0] - recent_days[i + 1][0]).days
                if diff == 1:
                    consecutive += 1
                else:
                    break
            
            if consecutive >= achievement.condition_value:
                should_unlock = True
        
        # 解锁成就
        if should_unlock:
            user_achievement = UserAchievement(
                user_id=user_id,
                achievement_id=achievement.id
            )
            db.add(user_achievement)
    
    db.commit()
