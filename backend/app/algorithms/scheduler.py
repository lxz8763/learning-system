"""
复习调度算法
基于优先级的复习任务调度
"""
from datetime import date, datetime, timedelta
from typing import List, Dict, Any
from dataclasses import dataclass
from enum import Enum


class Priority(Enum):
    """优先级枚举"""
    URGENT = 4      # 紧急（已逾期）
    HIGH = 3        # 高（今日到期）
    MEDIUM = 2      # 中（近期到期）
    LOW = 1         # 低（远期到期）


@dataclass
class ReviewTask:
    """复习任务"""
    word_id: int
    word: str
    priority: Priority
    due_date: date
    overdue_days: int = 0
    wrong_count: int = 0
    ease_factor: float = 2.5


class ReviewScheduler:
    """
    复习调度器
    
    功能：
    1. 根据复习日期和错误率计算优先级
    2. 生成每日复习任务列表
    3. 自适应调整复习数量
    """
    
    def __init__(self, daily_limit: int = 50):
        """
        初始化调度器
        
        Args:
            daily_limit: 每日最大复习数量
        """
        self.daily_limit = daily_limit
    
    def calculate_priority(
        self,
        due_date: date,
        wrong_count: int = 0,
        ease_factor: float = 2.5
    ) -> tuple[Priority, float]:
        """
        计算复习优先级和权重分数
        
        Args:
            due_date: 复习到期日期
            wrong_count: 错误次数
            ease_factor: 难度因子
            
        Returns:
            tuple[Priority, float]: (优先级, 权重分数)
        """
        today = date.today()
        days_until_due = (due_date - today).days
        
        # 基础优先级判断
        if days_until_due < 0:
            priority = Priority.URGENT
            base_score = 100 + abs(days_until_due) * 10  # 逾期越久分数越高
        elif days_until_due == 0:
            priority = Priority.HIGH
            base_score = 80
        elif days_until_due <= 3:
            priority = Priority.MEDIUM
            base_score = 50
        else:
            priority = Priority.LOW
            base_score = 20
        
        # 错误次数加权（错误越多优先级越高）
        error_weight = min(wrong_count * 5, 30)
        
        # 难度因子加权（越难优先级越高）
        difficulty_weight = max(0, (2.5 - ease_factor) * 10)
        
        final_score = base_score + error_weight + difficulty_weight
        
        return priority, final_score
    
    def schedule_reviews(
        self,
        word_records: List[Dict[str, Any]],
        limit: int = None
    ) -> List[ReviewTask]:
        """
        调度复习任务
        
        Args:
            word_records: 单词学习记录列表
            limit: 返回数量限制
            
        Returns:
            List[ReviewTask]: 排序后的复习任务列表
        """
        if limit is None:
            limit = self.daily_limit
        
        today = date.today()
        tasks = []
        
        for record in word_records:
            due_date = record.get('next_review_date', today)
            if isinstance(due_date, str):
                due_date = date.fromisoformat(due_date)
            
            # 只处理今日及之前需要复习的单词
            if due_date <= today:
                priority, score = self.calculate_priority(
                    due_date=due_date,
                    wrong_count=record.get('wrong_count', 0),
                    ease_factor=record.get('ease_factor', 2.5)
                )
                
                overdue_days = (today - due_date).days if due_date < today else 0
                
                task = ReviewTask(
                    word_id=record['word_id'],
                    word=record.get('word', ''),
                    priority=priority,
                    due_date=due_date,
                    overdue_days=overdue_days,
                    wrong_count=record.get('wrong_count', 0),
                    ease_factor=record.get('ease_factor', 2.5)
                )
                tasks.append((task, score))
        
        # 按分数降序排序
        tasks.sort(key=lambda x: x[1], reverse=True)
        
        # 返回限制数量的任务
        return [task for task, _ in tasks[:limit]]
    
    def get_daily_recommendation(
        self,
        total_words_to_review: int,
        user_avg_daily_reviews: int = 20
    ) -> Dict[str, int]:
        """
        获取每日复习推荐
        
        Args:
            total_words_to_review: 待复习总数
            user_avg_daily_reviews: 用户平均每日复习量
            
        Returns:
            Dict: 复习推荐信息
        """
        # 推荐复习量 = 用户平均量的1.2倍（略微提升）
        recommended = int(user_avg_daily_reviews * 1.2)
        
        # 如果待复习数较少，就全部复习
        if total_words_to_review <= recommended:
            return {
                "recommended_count": total_words_to_review,
                "message": "今日复习量较少，建议全部完成！"
            }
        
        # 如果待复习数过多，给出合理建议
        if total_words_to_review > recommended * 2:
            return {
                "recommended_count": recommended,
                "message": f"待复习单词较多({total_words_to_review}个)，建议优先复习{recommended}个高优先级单词"
            }
        
        return {
            "recommended_count": recommended,
            "message": f"建议今日复习{recommended}个单词"
        }


# 使用示例
if __name__ == "__main__":
    scheduler = ReviewScheduler()
    
    # 模拟单词记录
    mock_records = [
        {"word_id": 1, "word": "apple", "next_review_date": date.today(), "wrong_count": 0, "ease_factor": 2.5},
        {"word_id": 2, "word": "banana", "next_review_date": date.today() - timedelta(days=2), "wrong_count": 3, "ease_factor": 1.8},
        {"word_id": 3, "word": "cherry", "next_review_date": date.today() - timedelta(days=1), "wrong_count": 1, "ease_factor": 2.2},
    ]
    
    print("=== 复习任务调度 ===")
    tasks = scheduler.schedule_reviews(mock_records)
    for task in tasks:
        print(f"{task.word}: 优先级={task.priority.name}, 逾期={task.overdue_days}天, 错误={task.wrong_count}次")
