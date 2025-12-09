"""
学习相关 API
"""
from datetime import date, datetime
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.services.auth_service import get_current_user
from app.models.user import User
from app.models.learning import DailyTask, TodoItem
from app.schemas.learning import (
    DailyTaskResponse, DailyTaskCreate,
    TodoItemCreate, TodoItemResponse, TodoItemUpdate
)

router = APIRouter()


# ==================== 每日任务 ====================

@router.get("/daily-task", response_model=DailyTaskResponse)
async def get_today_task(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取今日学习任务"""
    today = date.today()
    task = db.query(DailyTask).filter(
        DailyTask.user_id == current_user.id,
        DailyTask.date == today
    ).first()
    
    if not task:
        # 创建今日任务
        task = DailyTask(
            user_id=current_user.id,
            date=today,
            planned_words=20,  # 默认每日学习20个单词
            planned_review=10  # 默认每日复习10个单词
        )
        db.add(task)
        db.commit()
        db.refresh(task)
    
    return task


@router.put("/daily-task")
async def update_daily_task(
    task_data: DailyTaskCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新今日学习任务进度"""
    today = date.today()
    task = db.query(DailyTask).filter(
        DailyTask.user_id == current_user.id,
        DailyTask.date == today
    ).first()
    
    if not task:
        raise HTTPException(status_code=404, detail="今日任务不存在")
    
    if task_data.completed_words is not None:
        task.completed_words = task_data.completed_words
    if task_data.completed_review is not None:
        task.completed_review = task_data.completed_review
    if task_data.study_duration is not None:
        task.study_duration = task_data.study_duration
    
    db.commit()
    db.refresh(task)
    
    return task


@router.post("/check-in")
async def daily_check_in(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """每日打卡"""
    today = date.today()
    task = db.query(DailyTask).filter(
        DailyTask.user_id == current_user.id,
        DailyTask.date == today
    ).first()
    
    if task and task.is_checked_in:
        return {"message": "今日已打卡", "streak_days": current_user.streak_days}
    
    # 更新连续打卡天数
    yesterday = date.today().replace(day=date.today().day - 1)
    yesterday_task = db.query(DailyTask).filter(
        DailyTask.user_id == current_user.id,
        DailyTask.date == yesterday,
        DailyTask.is_checked_in == True
    ).first()
    
    if yesterday_task:
        current_user.streak_days += 1
    else:
        current_user.streak_days = 1
    
    if not task:
        task = DailyTask(user_id=current_user.id, date=today)
        db.add(task)
    
    task.is_checked_in = True
    db.commit()
    
    return {
        "message": "打卡成功!",
        "streak_days": current_user.streak_days
    }


# ==================== 计划本 (Todo List) ====================

@router.get("/todos", response_model=List[TodoItemResponse])
async def get_todos(
    todo_type: Optional[str] = None,
    query_date: Optional[date] = None,
    show_all: bool = False,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取待办事项
    - todo_type: 任务类型 daily/weekly/monthly/yearly
    - query_date: 查询指定日期的待办，默认今日
    - show_all: 是否显示所有待办（不限日期和类型）
    """
    query = db.query(TodoItem).filter(TodoItem.user_id == current_user.id)
    
    if not show_all:
        if todo_type:
            query = query.filter(TodoItem.todo_type == todo_type)
        else:
            target_date = query_date or date.today()
            query = query.filter(TodoItem.date == target_date)
    
    todos = query.order_by(TodoItem.priority.desc(), TodoItem.due_date.asc().nullslast(), TodoItem.created_at).all()
    return todos


@router.post("/todos", response_model=TodoItemResponse)
async def create_todo(
    todo_data: TodoItemCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """创建待办事项"""
    todo = TodoItem(
        user_id=current_user.id,
        content=todo_data.content,
        priority=todo_data.priority,
        todo_type=todo_data.todo_type,
        due_date=todo_data.due_date,
        date=date.today()
    )
    db.add(todo)
    db.commit()
    db.refresh(todo)
    return todo


@router.put("/todos/{todo_id}", response_model=TodoItemResponse)
async def update_todo(
    todo_id: int,
    todo_data: TodoItemUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新待办事项"""
    todo = db.query(TodoItem).filter(
        TodoItem.id == todo_id,
        TodoItem.user_id == current_user.id
    ).first()
    
    if not todo:
        raise HTTPException(status_code=404, detail="待办事项不存在")
    
    if todo_data.content is not None:
        todo.content = todo_data.content
    if todo_data.is_completed is not None:
        todo.is_completed = todo_data.is_completed
        if todo_data.is_completed:
            todo.completed_at = datetime.utcnow()
        else:
            todo.completed_at = None
    if todo_data.priority is not None:
        todo.priority = todo_data.priority
    if todo_data.todo_type is not None:
        todo.todo_type = todo_data.todo_type
    if todo_data.due_date is not None:
        todo.due_date = todo_data.due_date
    
    db.commit()
    db.refresh(todo)
    return todo


@router.delete("/todos/{todo_id}")
async def delete_todo(
    todo_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """删除待办事项"""
    todo = db.query(TodoItem).filter(
        TodoItem.id == todo_id,
        TodoItem.user_id == current_user.id
    ).first()
    
    if not todo:
        raise HTTPException(status_code=404, detail="待办事项不存在")
    
    db.delete(todo)
    db.commit()
    return {"message": "删除成功"}


@router.get("/todos/stats")
async def get_todo_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取待办事项统计"""
    today = date.today()
    
    def count_by_type(todo_type: str, completed: bool = None):
        query = db.query(TodoItem).filter(
            TodoItem.user_id == current_user.id,
            TodoItem.todo_type == todo_type
        )
        if completed is not None:
            query = query.filter(TodoItem.is_completed == completed)
        return query.count()
    
    # 各类型统计
    stats = {
        "daily": {
            "total": count_by_type("daily"),
            "completed": count_by_type("daily", True),
            "pending": count_by_type("daily", False)
        },
        "weekly": {
            "total": count_by_type("weekly"),
            "completed": count_by_type("weekly", True),
            "pending": count_by_type("weekly", False)
        },
        "monthly": {
            "total": count_by_type("monthly"),
            "completed": count_by_type("monthly", True),
            "pending": count_by_type("monthly", False)
        },
        "yearly": {
            "total": count_by_type("yearly"),
            "completed": count_by_type("yearly", True),
            "pending": count_by_type("yearly", False)
        }
    }
    
    # 即将到期（3天内）
    from datetime import timedelta
    three_days_later = today + timedelta(days=3)
    upcoming_due = db.query(TodoItem).filter(
        TodoItem.user_id == current_user.id,
        TodoItem.is_completed == False,
        TodoItem.due_date != None,
        TodoItem.due_date <= three_days_later
    ).count()
    
    # 已过期
    overdue = db.query(TodoItem).filter(
        TodoItem.user_id == current_user.id,
        TodoItem.is_completed == False,
        TodoItem.due_date != None,
        TodoItem.due_date < today
    ).count()
    
    stats["upcoming_due"] = upcoming_due
    stats["overdue"] = overdue
    
    return stats


@router.post("/record-duration")
async def record_study_duration(
    minutes: int = Query(..., description="学习时长（分钟）"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """记录学习时长（分钟）"""
    today = date.today()
    task = db.query(DailyTask).filter(
        DailyTask.user_id == current_user.id,
        DailyTask.date == today
    ).first()
    
    if not task:
        task = DailyTask(
            user_id=current_user.id,
            date=today,
            planned_words=20,
            planned_review=10
        )
        db.add(task)
    
    task.study_duration += minutes
    db.commit()
    
    return {
        "message": "学习时长已记录",
        "total_duration": task.study_duration
    }
