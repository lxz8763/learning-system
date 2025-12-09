"""
社区 API
"""
from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.orm import Session
from sqlalchemy import desc, func, or_, and_
from typing import List, Optional
import os
import uuid
from datetime import datetime

from app.core.database import get_db
from app.services.auth_service import get_current_user, get_current_user_optional
from app.models.user import User
from app.models.community import Post, Comment, PostLike, PostFavorite, Follow, UserPoint, Mention, Notification
from app.schemas.community import (
    PostCreate, PostUpdate, PostResponse, PostListResponse,
    CommentCreate, CommentResponse,
    UserCommunityProfile, UserCommunityStats, UserBrief,
    CategoryStats, HotTopic
)

router = APIRouter(prefix="/community", tags=["community"])

# 图片上传目录
UPLOAD_DIR = "uploads/community"
os.makedirs(UPLOAD_DIR, exist_ok=True)


# ========== 用户搜索（用于@提及） ==========

@router.get("/search-users")
def search_users(
    keyword: str = Query(..., min_length=1),
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """搜索用户（用于@提及）"""
    users = db.query(User).filter(
        User.username.contains(keyword)
    ).limit(limit).all()
    
    return [
        {
            "id": user.id,
            "username": user.username,
            "nickname": user.nickname,
            "avatar": user.avatar
        }
        for user in users
    ]


# ========== 图片上传 ==========

@router.post("/upload-image")
async def upload_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user)
):
    """上传图片"""
    # 验证文件类型
    allowed_types = ["image/jpeg", "image/png", "image/gif", "image/webp"]
    if file.content_type not in allowed_types:
        raise HTTPException(status_code=400, detail="只支持 JPG, PNG, GIF, WEBP 格式的图片")
    
    # 验证文件大小（5MB）
    content = await file.read()
    if len(content) > 5 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="图片大小不能超过 5MB")
    
    # 生成唯一文件名
    ext = file.filename.split('.')[-1] if '.' in file.filename else 'jpg'
    filename = f"{uuid.uuid4()}.{ext}"
    filepath = os.path.join(UPLOAD_DIR, filename)
    
    # 保存文件
    with open(filepath, "wb") as f:
        f.write(content)
    
    # 返回URL
    return {"url": f"/uploads/community/{filename}"}


# ========== 帖子相关 ==========

@router.get("/posts", response_model=PostListResponse)
def get_posts(
    category: Optional[str] = None,
    keyword: Optional[str] = None,
    sort_by: str = "latest",  # latest, hot, essence
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """获取帖子列表"""
    # 只显示审核通过且未删除的帖子
    query = db.query(Post).filter(
        Post.is_deleted == False,
        Post.status == "approved"
    )
    
    # 分类筛选
    if category:
        query = query.filter(Post.category == category)
    
    # 关键词搜索
    if keyword:
        query = query.filter(
            or_(
                Post.title.contains(keyword),
                Post.content.contains(keyword),
                Post.tags.contains(keyword)
            )
        )
    
    # 排序
    if sort_by == "hot":
        # 热度 = 浏览*0.1 + 点赞*2 + 评论*3
        query = query.order_by(
            desc(Post.view_count * 0.1 + Post.like_count * 2 + Post.comment_count * 3)
        )
    elif sort_by == "essence":
        query = query.filter(Post.is_essence == True).order_by(desc(Post.created_at))
    else:  # latest
        query = query.order_by(desc(Post.is_pinned), desc(Post.created_at))
    
    # 分页
    total = query.count()
    posts = query.offset((page - 1) * page_size).limit(page_size).all()
    
    # 获取当前用户的点赞和收藏信息（如果已登录）
    liked_post_ids = set()
    favorited_post_ids = set()
    
    if current_user:
        post_ids = [p.id for p in posts]
        user_likes = db.query(PostLike.post_id).filter(
            PostLike.user_id == current_user.id,
            PostLike.post_id.in_(post_ids)
        ).all()
        liked_post_ids = {like[0] for like in user_likes}
        
        user_favorites = db.query(PostFavorite.post_id).filter(
            PostFavorite.user_id == current_user.id,
            PostFavorite.post_id.in_(post_ids)
        ).all()
        favorited_post_ids = {fav[0] for fav in user_favorites}
    
    # 构建响应
    post_responses = []
    for post in posts:
        post_dict = {
            "id": post.id,
            "title": post.title,
            "content": post.content,
            "category": post.category,
            "tags": post.tags,
            "images": post.images,
            "user_id": post.user_id,
            "view_count": post.view_count,
            "like_count": post.like_count,
            "comment_count": post.comment_count,
            "is_pinned": post.is_pinned,
            "is_essence": post.is_essence,
            "created_at": post.created_at,
            "updated_at": post.updated_at,
            "user": post.user,
            "is_liked": post.id in liked_post_ids,
            "is_favorited": post.id in favorited_post_ids
        }
        post_responses.append(PostResponse(**post_dict))
    
    return {
        "posts": post_responses,
        "total": total,
        "page": page,
        "page_size": page_size
    }


@router.get("/posts/{post_id}", response_model=PostResponse)
def get_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """获取帖子详情"""
    post = db.query(Post).filter(
        Post.id == post_id,
        Post.is_deleted == False,
        Post.status == "approved"
    ).first()
    
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    
    # 增加浏览量
    post.view_count += 1
    db.commit()
    
    # 检查点赞和收藏状态（如果已登录）
    is_liked = False
    is_favorited = False
    
    if current_user:
        is_liked = db.query(PostLike).filter(
            PostLike.post_id == post_id,
            PostLike.user_id == current_user.id
        ).first() is not None
        
        is_favorited = db.query(PostFavorite).filter(
            PostFavorite.post_id == post_id,
            PostFavorite.user_id == current_user.id
        ).first() is not None
    
    return PostResponse(
        id=post.id,
        title=post.title,
        content=post.content,
        category=post.category,
        tags=post.tags,
        images=post.images,
        user_id=post.user_id,
        view_count=post.view_count,
        like_count=post.like_count,
        comment_count=post.comment_count,
        is_pinned=post.is_pinned,
        is_essence=post.is_essence,
        created_at=post.created_at,
        updated_at=post.updated_at,
        user=post.user,
        is_liked=is_liked,
        is_favorited=is_favorited
    )


@router.post("/posts", response_model=PostResponse)
def create_post(
    post_data: PostCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建帖子"""
    post = Post(
        user_id=current_user.id,
        **post_data.dict()
    )
    db.add(post)
    db.commit()
    db.refresh(post)
    
    # 处理@提及
    process_mentions(db, post.content, post.id, None, current_user.id)
    
    # 增加积分
    add_points(db, current_user.id, 10, "post", post.id, "发布帖子")
    
    return PostResponse(
        id=post.id,
        title=post.title,
        content=post.content,
        category=post.category,
        tags=post.tags,
        images=post.images,
        user_id=post.user_id,
        view_count=post.view_count,
        like_count=post.like_count,
        comment_count=post.comment_count,
        is_pinned=post.is_pinned,
        is_essence=post.is_essence,
        created_at=post.created_at,
        updated_at=post.updated_at,
        user=current_user,
        is_liked=False,
        is_favorited=False
    )


@router.put("/posts/{post_id}", response_model=PostResponse)
def update_post(
    post_id: int,
    post_data: PostUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新帖子"""
    post = db.query(Post).filter(
        Post.id == post_id,
        Post.is_deleted == False
    ).first()
    
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    
    if post.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="无权限修改此帖子")
    
    # 更新字段
    for key, value in post_data.dict(exclude_unset=True).items():
        setattr(post, key, value)
    
    db.commit()
    db.refresh(post)
    
    is_liked = db.query(PostLike).filter(
        PostLike.post_id == post_id,
        PostLike.user_id == current_user.id
    ).first() is not None
    
    is_favorited = db.query(PostFavorite).filter(
        PostFavorite.post_id == post_id,
        PostFavorite.user_id == current_user.id
    ).first() is not None
    
    return PostResponse(
        id=post.id,
        title=post.title,
        content=post.content,
        category=post.category,
        user_id=post.user_id,
        view_count=post.view_count,
        like_count=post.like_count,
        comment_count=post.comment_count,
        is_pinned=post.is_pinned,
        is_essence=post.is_essence,
        created_at=post.created_at,
        updated_at=post.updated_at,
        user=post.user,
        is_liked=is_liked,
        is_favorited=is_favorited
    )


@router.delete("/posts/{post_id}")
def delete_post(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除帖子"""
    post = db.query(Post).filter(Post.id == post_id).first()
    
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    
    if post.user_id != current_user.id and not current_user.is_admin:
        raise HTTPException(status_code=403, detail="无权限删除此帖子")
    
    # 软删除
    post.is_deleted = True
    db.commit()
    
    return {"message": "删除成功"}


# ========== 点赞相关 ==========

@router.post("/posts/{post_id}/like")
def toggle_like(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """点赞/取消点赞"""
    post = db.query(Post).filter(
        Post.id == post_id,
        Post.is_deleted == False,
        Post.status == "approved"
    ).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    
    existing_like = db.query(PostLike).filter(
        PostLike.post_id == post_id,
        PostLike.user_id == current_user.id
    ).first()
    
    if existing_like:
        # 取消点赞
        db.delete(existing_like)
        post.like_count = max(0, post.like_count - 1)
        db.commit()
        return {"is_liked": False, "like_count": post.like_count}
    else:
        # 点赞
        like = PostLike(post_id=post_id, user_id=current_user.id)
        db.add(like)
        post.like_count += 1
        db.commit()
        
        # 给帖子作者增加积分
        if post.user_id != current_user.id:
            add_points(db, post.user_id, 2, "be_liked", post_id, "帖子被点赞")
            # 创建通知
            create_notification(
                db, post.user_id, "like",
                f"{current_user.username} 赞了你的帖子",
                current_user.id, post_id, None
            )
        
        return {"is_liked": True, "like_count": post.like_count}


@router.post("/posts/{post_id}/favorite")
def toggle_favorite(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """收藏/取消收藏"""
    post = db.query(Post).filter(
        Post.id == post_id,
        Post.is_deleted == False,
        Post.status == "approved"
    ).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    
    existing_favorite = db.query(PostFavorite).filter(
        PostFavorite.post_id == post_id,
        PostFavorite.user_id == current_user.id
    ).first()
    
    if existing_favorite:
        # 取消收藏
        db.delete(existing_favorite)
        db.commit()
        return {"is_favorited": False}
    else:
        # 收藏
        favorite = PostFavorite(post_id=post_id, user_id=current_user.id)
        db.add(favorite)
        db.commit()
        return {"is_favorited": True}


# ========== 评论相关 ==========

@router.get("/posts/{post_id}/comments", response_model=List[CommentResponse])
def get_comments(
    post_id: int,
    db: Session = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """获取帖子评论"""
    comments = db.query(Comment).filter(
        Comment.post_id == post_id,
        Comment.is_deleted == False,
        Comment.parent_id == None  # 只获取一级评论
    ).order_by(Comment.created_at).all()
    
    # 构建评论树
    result = []
    for comment in comments:
        # 获取回复
        replies = db.query(Comment).filter(
            Comment.parent_id == comment.id,
            Comment.is_deleted == False
        ).order_by(Comment.created_at).all()
        
        reply_list = [
            CommentResponse(
                id=r.id,
                content=r.content,
                post_id=r.post_id,
                user_id=r.user_id,
                parent_id=r.parent_id,
                like_count=r.like_count,
                created_at=r.created_at,
                user=r.user,
                replies=[],
                is_liked=False
            )
            for r in replies
        ]
        
        result.append(CommentResponse(
            id=comment.id,
            content=comment.content,
            post_id=comment.post_id,
            user_id=comment.user_id,
            parent_id=comment.parent_id,
            like_count=comment.like_count,
            created_at=comment.created_at,
            user=comment.user,
            replies=reply_list,
            is_liked=False
        ))
    
    return result


@router.post("/posts/{post_id}/comments", response_model=CommentResponse)
def create_comment(
    post_id: int,
    comment_data: CommentCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """发表评论"""
    post = db.query(Post).filter(
        Post.id == post_id,
        Post.is_deleted == False,
        Post.status == "approved"
    ).first()
    if not post:
        raise HTTPException(status_code=404, detail="帖子不存在")
    
    comment = Comment(
        post_id=post_id,
        user_id=current_user.id,
        **comment_data.dict()
    )
    db.add(comment)
    
    # 更新帖子评论数
    post.comment_count += 1
    
    db.commit()
    db.refresh(comment)
    
    # 处理@提及
    process_mentions(db, comment.content, post_id, comment.id, current_user.id)
    
    # 增加积分
    add_points(db, current_user.id, 5, "comment", comment.id, "发表评论")
    
    # 给帖子作者创建通知
    if post.user_id != current_user.id:
        create_notification(
            db, post.user_id, "comment",
            f"{current_user.username} 评论了你的帖子",
            current_user.id, post_id, comment.id
        )
    
    return CommentResponse(
        id=comment.id,
        content=comment.content,
        post_id=comment.post_id,
        user_id=comment.user_id,
        parent_id=comment.parent_id,
        like_count=comment.like_count,
        created_at=comment.created_at,
        user=current_user,
        replies=[],
        is_liked=False
    )


# ========== 用户社区主页 ==========

@router.get("/users/{user_id}/profile", response_model=UserCommunityProfile)
def get_user_profile(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取用户社区主页"""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    # 统计信息
    total_posts = db.query(func.count(Post.id)).filter(
        Post.user_id == user_id,
        Post.is_deleted == False
    ).scalar()
    
    total_comments = db.query(func.count(Comment.id)).filter(
        Comment.user_id == user_id,
        Comment.is_deleted == False
    ).scalar()
    
    # 优化：使用join代替子查询
    total_likes = db.query(func.count(PostLike.id)).join(
        Post, PostLike.post_id == Post.id
    ).filter(Post.user_id == user_id).scalar()
    
    total_favorites = db.query(func.count(PostFavorite.id)).filter(
        PostFavorite.user_id == user_id
    ).scalar()
    
    total_points = db.query(func.coalesce(func.sum(UserPoint.points), 0)).filter(
        UserPoint.user_id == user_id
    ).scalar()
    
    follower_count = db.query(func.count(Follow.id)).filter(
        Follow.following_id == user_id
    ).scalar()
    
    following_count = db.query(func.count(Follow.id)).filter(
        Follow.follower_id == user_id
    ).scalar()
    
    # 最近帖子
    recent_posts = db.query(Post).filter(
        Post.user_id == user_id,
        Post.is_deleted == False,
        Post.status == "approved"
    ).order_by(desc(Post.created_at)).limit(10).all()
    
    # 是否已关注
    is_following = db.query(Follow).filter(
        Follow.follower_id == current_user.id,
        Follow.following_id == user_id
    ).first() is not None
    
    # 构造返回数据
    user_brief = {
        "id": user.id,
        "username": user.username,
        "nickname": user.nickname,
        "avatar": user.avatar
    }
    
    return {
        "user": user_brief,
        "stats": {
            "total_posts": total_posts,
            "total_comments": total_comments,
            "total_likes": total_likes,
            "total_favorites": total_favorites,
            "total_points": total_points,
            "follower_count": follower_count,
            "following_count": following_count
        },
        "is_following": is_following,
        "recent_posts": [
            {
                **p.__dict__,
                "user": user_brief,
                "is_liked": False,
                "is_favorited": False
            }
            for p in recent_posts
        ]
    }


# ========== 关注相关 ==========

@router.post("/users/{user_id}/follow")
def toggle_follow(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """关注/取消关注"""
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="不能关注自己")
    
    target_user = db.query(User).filter(User.id == user_id).first()
    if not target_user:
        raise HTTPException(status_code=404, detail="用户不存在")
    
    existing_follow = db.query(Follow).filter(
        Follow.follower_id == current_user.id,
        Follow.following_id == user_id
    ).first()
    
    if existing_follow:
        # 取消关注
        db.delete(existing_follow)
        db.commit()
        return {"is_following": False}
    else:
        # 关注
        follow = Follow(follower_id=current_user.id, following_id=user_id)
        db.add(follow)
        db.commit()
        
        # 创建通知
        create_notification(
            db, user_id, "follow",
            f"{current_user.username} 关注了你",
            current_user.id, None, None
        )
        
        return {"is_following": True}


@router.get("/users/{user_id}/comments")
def get_user_comments(
    user_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """获取用户的评论列表"""
    total = db.query(func.count(Comment.id)).filter(
        Comment.user_id == user_id,
        Comment.is_deleted == False
    ).scalar()
    
    comments = db.query(Comment).filter(
        Comment.user_id == user_id,
        Comment.is_deleted == False
    ).order_by(desc(Comment.created_at)).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    return {
        "comments": [
            {
                "id": c.id,
                "content": c.content,
                "created_at": c.created_at,
                "like_count": c.like_count,
                "post": {
                    "id": c.post.id,
                    "title": c.post.title
                } if c.post else None
            }
            for c in comments
        ],
        "total": total
    }


@router.get("/users/{user_id}/followers")
def get_user_followers(
    user_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """获取用户的粉丝列表"""
    total = db.query(func.count(Follow.id)).filter(
        Follow.following_id == user_id
    ).scalar()
    
    follows = db.query(Follow).filter(
        Follow.following_id == user_id
    ).offset((page - 1) * page_size).limit(page_size).all()
    
    followers = []
    for follow in follows:
        user = follow.follower
        if user:
            followers.append({
                "id": user.id,
                "username": user.username,
                "nickname": user.nickname,
                "avatar": user.avatar
            })
    
    return {
        "followers": followers,
        "total": total
    }


@router.get("/users/{user_id}/following")
def get_user_following(
    user_id: int,
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    db: Session = Depends(get_db)
):
    """获取用户的关注列表"""
    total = db.query(func.count(Follow.id)).filter(
        Follow.follower_id == user_id
    ).scalar()
    
    follows = db.query(Follow).filter(
        Follow.follower_id == user_id
    ).offset((page - 1) * page_size).limit(page_size).all()
    
    following = []
    for follow in follows:
        user = follow.following
        if user:
            following.append({
                "id": user.id,
                "username": user.username,
                "nickname": user.nickname,
                "avatar": user.avatar
            })
    
    return {
        "following": following,
        "total": total
    }


# ========== 统计数据 ==========

@router.get("/stats/categories", response_model=List[CategoryStats])
def get_category_stats(db: Session = Depends(get_db)):
    """获取分类统计"""
    stats = db.query(
        Post.category,
        func.count(Post.id).label('count')
    ).filter(
        Post.is_deleted == False,
        Post.status == "approved"
    ).group_by(Post.category).all()
    
    category_labels = {
        "learning": "学习心得",
        "campus": "校园生活",
        "resource": "资源分享",
        "qa": "问答求助",
        "chat": "闲聊灌水"
    }
    
    return [
        {
            "category": stat[0],
            "count": stat[1],
            "label": category_labels.get(stat[0], stat[0])
        }
        for stat in stats
    ]


@router.get("/stats/hot-topics", response_model=List[HotTopic])
def get_hot_topics(
    limit: int = Query(10, ge=1, le=50),
    db: Session = Depends(get_db)
):
    """获取热门话题"""
    # 简单实现：统计标签使用频率
    posts = db.query(Post.tags).filter(
        Post.is_deleted == False,
        Post.status == "approved",
        Post.tags != None,
        Post.tags != ""
    ).all()
    
    tag_count = {}
    for post in posts:
        if post.tags:
            tags = [t.strip() for t in post.tags.split(',')]
            for tag in tags:
                if tag:
                    tag_count[tag] = tag_count.get(tag, 0) + 1
    
    # 排序并取前N个
    hot_topics = sorted(tag_count.items(), key=lambda x: x[1], reverse=True)[:limit]
    
    return [
        {"tag": tag, "count": count}
        for tag, count in hot_topics
    ]


# ========== 工具函数 ==========

def add_points(db: Session, user_id: int, points: int, action_type: str, related_id: int, description: str):
    """增加用户积分"""
    point_record = UserPoint(
        user_id=user_id,
        points=points,
        action_type=action_type,
        related_id=related_id,
        description=description
    )
    db.add(point_record)
    db.commit()


def process_mentions(db: Session, content: str, post_id: int, comment_id: int, mentioned_by: int):
    """处理@提及"""
    import re
    # 匹配 @username 格式
    mentions = re.findall(r'@(\w+)', content)
    
    for username in set(mentions):  # 去重
        # 查找用户
        user = db.query(User).filter(User.username == username).first()
        if user and user.id != mentioned_by:  # 不能@自己
            # 创建提及记录
            mention = Mention(
                user_id=user.id,
                post_id=post_id if post_id else None,
                comment_id=comment_id if comment_id else None,
                mentioned_by=mentioned_by
            )
            db.add(mention)
            
            # 创建通知
            mentioner = db.query(User).filter(User.id == mentioned_by).first()
            create_notification(
                db, user.id, "mention",
                f"{mentioner.username} 在{'帖子' if post_id else '评论'}中提到了你",
                mentioned_by, post_id, comment_id
            )
    
    db.commit()


def create_notification(db: Session, user_id: int, noti_type: str, content: str, 
                       related_user_id: int = None, post_id: int = None, comment_id: int = None):
    """创建通知"""
    notification = Notification(
        user_id=user_id,
        type=noti_type,
        content=content,
        related_user_id=related_user_id,
        post_id=post_id,
        comment_id=comment_id
    )
    db.add(notification)
    db.commit()


# ========== 通知API ==========

@router.get("/notifications")
def get_notifications(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    unread_only: bool = False,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取通知列表"""
    query = db.query(Notification).filter(Notification.user_id == current_user.id)
    
    if unread_only:
        query = query.filter(Notification.is_read == False)
    
    total = query.count()
    notifications = query.order_by(desc(Notification.created_at)).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    return {
        "notifications": [
            {
                "id": n.id,
                "type": n.type,
                "content": n.content,
                "related_user": {
                    "id": n.related_user.id if n.related_user else None,
                    "username": n.related_user.username if n.related_user else None,
                    "avatar": n.related_user.avatar if n.related_user else None
                } if n.related_user else None,
                "post_id": n.post_id,
                "comment_id": n.comment_id,
                "is_read": n.is_read,
                "created_at": n.created_at
            }
            for n in notifications
        ],
        "total": total,
        "unread_count": db.query(func.count(Notification.id)).filter(
            Notification.user_id == current_user.id,
            Notification.is_read == False
        ).scalar()
    }


@router.put("/notifications/{notification_id}/read")
def mark_notification_read(
    notification_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """标记通知已读"""
    notification = db.query(Notification).filter(
        Notification.id == notification_id,
        Notification.user_id == current_user.id
    ).first()
    
    if not notification:
        raise HTTPException(status_code=404, detail="通知不存在")
    
    notification.is_read = True
    db.commit()
    
    return {"success": True}


@router.put("/notifications/read-all")
def mark_all_read(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """标记全部已读"""
    db.query(Notification).filter(
        Notification.user_id == current_user.id,
        Notification.is_read == False
    ).update({"is_read": True})
    db.commit()
    
    return {"success": True}
