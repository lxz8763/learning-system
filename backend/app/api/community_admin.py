"""
社区管理端API
"""
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, desc, or_
from typing import List, Optional
from datetime import datetime, timedelta

from app.core.database import get_db
from app.services.auth_service import get_current_user
from app.models.user import User
from app.models.community import Post, Comment, PostLike, PostFavorite, Follow, UserPoint

router = APIRouter(prefix="/admin/community", tags=["社区管理"])


def check_admin(current_user: User = Depends(get_current_user)):
    """检查是否为管理员"""
    if not current_user.is_admin:
        raise HTTPException(status_code=403, detail="需要管理员权限")
    return current_user


# ========== 统计数据 ==========

@router.get("/stats")
def get_admin_stats(
    db: Session = Depends(get_db),
    admin: User = Depends(check_admin)
):
    """获取社区统计数据"""
    # 总帖子数
    total_posts = db.query(func.count(Post.id)).filter(Post.is_deleted == False).scalar()
    
    # 总评论数
    total_comments = db.query(func.count(Comment.id)).filter(Comment.is_deleted == False).scalar()
    
    # 活跃用户数（发过帖或评论的用户）
    post_users = db.query(Post.user_id).filter(Post.is_deleted == False).distinct()
    comment_users = db.query(Comment.user_id).filter(Comment.is_deleted == False).distinct()
    total_users = post_users.union(comment_users).count()
    
    # 今日新帖
    today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    today_posts = db.query(func.count(Post.id)).filter(
        Post.created_at >= today,
        Post.is_deleted == False
    ).scalar()
    
    # 待审核帖子
    pending_posts = db.query(func.count(Post.id)).filter(
        Post.status == "pending",
        Post.is_deleted == False
    ).scalar()
    
    # 举报数量（可扩展）
    reports = 0
    
    return {
        "total_posts": total_posts,
        "total_comments": total_comments,
        "total_users": total_users,
        "today_posts": today_posts,
        "pending_posts": pending_posts,
        "reports": reports
    }


# ========== 帖子管理 ==========

@router.get("/posts")
def get_admin_posts(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: Optional[str] = None,
    status: Optional[str] = None,  # normal, deleted, pinned, essence
    keyword: Optional[str] = None,
    db: Session = Depends(get_db),
    admin: User = Depends(check_admin)
):
    """获取所有帖子（包括已删除）"""
    query = db.query(Post)
    
    # 分类筛选
    if category:
        query = query.filter(Post.category == category)
    
    # 状态筛选
    if status == "deleted":
        query = query.filter(Post.is_deleted == True)
    elif status == "pending":
        query = query.filter(Post.status == "pending", Post.is_deleted == False)
    elif status == "rejected":
        query = query.filter(Post.status == "rejected")
    elif status == "pinned":
        query = query.filter(Post.is_pinned == True, Post.is_deleted == False)
    elif status == "essence":
        query = query.filter(Post.is_essence == True, Post.is_deleted == False)
    elif status == "normal":
        query = query.filter(
            Post.is_deleted == False,
            Post.status == "approved",
            Post.is_pinned == False,
            Post.is_essence == False
        )
    
    # 关键词搜索
    if keyword:
        query = query.filter(
            or_(
                Post.title.contains(keyword),
                Post.content.contains(keyword)
            )
        )
    
    # 总数
    total = query.count()
    
    # 分页并预加载用户信息
    from sqlalchemy.orm import joinedload
    posts = query.options(joinedload(Post.user)).order_by(desc(Post.created_at)).offset((page - 1) * page_size).limit(page_size).all()
    
    return {
        "posts": posts,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.put("/posts/{post_id}/pin")
def toggle_pin_post(
    post_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(check_admin)
):
    """置顶/取消置顶帖子"""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    
    post.is_pinned = not post.is_pinned
    db.commit()
    
    return {"is_pinned": post.is_pinned, "message": "置顶成功" if post.is_pinned else "取消置顶成功"}


@router.put("/posts/{post_id}/essence")
def toggle_essence_post(
    post_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(check_admin)
):
    """加精/取消精华帖子"""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    
    post.is_essence = not post.is_essence
    db.commit()
    
    return {"is_essence": post.is_essence, "message": "加精成功" if post.is_essence else "取消精华成功"}


@router.delete("/posts/{post_id}")
def admin_delete_post(
    post_id: int,
    permanent: bool = Query(False, description="是否永久删除"),
    db: Session = Depends(get_db),
    admin: User = Depends(check_admin)
):
    """删除帖子（软删除或永久删除）"""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    
    if permanent:
        # 永久删除
        db.delete(post)
        message = "帖子已永久删除"
    else:
        # 软删除
        post.is_deleted = True
        message = "帖子已删除"
    
    db.commit()
    return {"message": message}


@router.put("/posts/{post_id}/restore")
def restore_post(
    post_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(check_admin)
):
    """恢复已删除的帖子"""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    
    post.is_deleted = False
    db.commit()
    
    return {"message": "帖子已恢复"}


@router.put("/posts/{post_id}/approve")
def approve_post(
    post_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(check_admin)
):
    """通过审核"""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    
    post.status = "approved"
    db.commit()
    
    return {"message": "审核通过"}


@router.put("/posts/{post_id}/reject")
def reject_post(
    post_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(check_admin)
):
    """拒绝审核"""
    post = db.query(Post).filter(Post.id == post_id).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    
    post.status = "rejected"
    post.is_deleted = True  # 拒绝的帖子标记为已删除
    db.commit()
    
    return {"message": "已拒绝该帖子"}


# ========== 评论管理 ==========

@router.get("/comments")
def get_admin_comments(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    post_id: Optional[int] = None,
    user_id: Optional[int] = None,
    db: Session = Depends(get_db),
    admin: User = Depends(check_admin)
):
    """获取所有评论"""
    query = db.query(Comment)
    
    if post_id:
        query = query.filter(Comment.post_id == post_id)
    
    if user_id:
        query = query.filter(Comment.user_id == user_id)
    
    total = query.count()
    comments = query.order_by(desc(Comment.created_at)).offset((page - 1) * page_size).limit(page_size).all()
    
    return {
        "comments": comments,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.delete("/comments/{comment_id}")
def admin_delete_comment(
    comment_id: int,
    permanent: bool = Query(False),
    db: Session = Depends(get_db),
    admin: User = Depends(check_admin)
):
    """删除评论"""
    comment = db.query(Comment).filter(Comment.id == comment_id).first()
    if not comment:
        raise HTTPException(status_code=404, detail="评论不存在")
    
    if permanent:
        # 更新帖子评论数
        post = db.query(Post).filter(Post.id == comment.post_id).first()
        if post:
            post.comment_count = max(0, post.comment_count - 1)
        db.delete(comment)
        message = "评论已永久删除"
    else:
        comment.is_deleted = True
        message = "评论已删除"
    
    db.commit()
    return {"message": message}


# ========== 用户管理 ==========

@router.get("/users/active")
def get_active_users(
    days: int = Query(7, ge=1, le=30),
    limit: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    admin: User = Depends(check_admin)
):
    """获取活跃用户"""
    since = datetime.now() - timedelta(days=days)
    
    # 统计用户发帖数和评论数
    user_stats = db.query(
        User.id,
        User.username,
        User.avatar,
        func.count(Post.id).label('post_count')
    ).outerjoin(
        Post, (Post.user_id == User.id) & (Post.created_at >= since) & (Post.is_deleted == False)
    ).group_by(User.id).order_by(desc('post_count')).limit(limit).all()
    
    return [
        {
            "user_id": stat[0],
            "username": stat[1],
            "avatar": stat[2],
            "post_count": stat[3]
        }
        for stat in user_stats
    ]


@router.get("/users/{user_id}/stats")
def get_user_community_stats(
    user_id: int,
    db: Session = Depends(get_db),
    admin: User = Depends(check_admin)
):
    """获取用户社区统计"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    # 发帖数
    post_count = db.query(func.count(Post.id)).filter(
        Post.user_id == user_id,
        Post.is_deleted == False
    ).scalar()
    
    # 评论数
    comment_count = db.query(func.count(Comment.id)).filter(
        Comment.user_id == user_id,
        Comment.is_deleted == False
    ).scalar()
    
    # 获赞数
    like_count = db.query(func.count(PostLike.id)).join(
        Post, Post.id == PostLike.post_id
    ).filter(Post.user_id == user_id).scalar()
    
    # 总积分
    total_points = db.query(func.sum(UserPoint.points)).filter(
        UserPoint.user_id == user_id
    ).scalar() or 0
    
    # 关注数
    following_count = db.query(func.count(Follow.id)).filter(
        Follow.follower_id == user_id
    ).scalar()
    
    # 粉丝数
    follower_count = db.query(func.count(Follow.id)).filter(
        Follow.following_id == user_id
    ).scalar()
    
    return {
        "user_id": user_id,
        "username": user.username,
        "post_count": post_count,
        "comment_count": comment_count,
        "like_count": like_count,
        "total_points": total_points,
        "following_count": following_count,
        "follower_count": follower_count
    }


# ========== 数据分析 ==========

@router.get("/analytics/trends")
def get_trends(
    days: int = Query(7, ge=1, le=30),
    db: Session = Depends(get_db),
    admin: User = Depends(check_admin)
):
    """获取社区趋势数据"""
    result = []
    
    for i in range(days):
        date = datetime.now() - timedelta(days=i)
        date_start = date.replace(hour=0, minute=0, second=0, microsecond=0)
        date_end = date_start + timedelta(days=1)
        
        # 当日发帖数
        posts = db.query(func.count(Post.id)).filter(
            Post.created_at >= date_start,
            Post.created_at < date_end,
            Post.is_deleted == False
        ).scalar()
        
        # 当日评论数
        comments = db.query(func.count(Comment.id)).filter(
            Comment.created_at >= date_start,
            Comment.created_at < date_end,
            Comment.is_deleted == False
        ).scalar()
        
        result.insert(0, {
            "date": date_start.strftime("%Y-%m-%d"),
            "posts": posts,
            "comments": comments
        })
    
    return result
