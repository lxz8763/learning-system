"""
社区模块数据模式
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


# ========== 帖子相关 ==========

class PostBase(BaseModel):
    """帖子基础模型"""
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=1)
    category: str = Field(..., pattern="^(learning|campus|resource|qa|chat)$")
    tags: Optional[str] = None
    images: Optional[str] = None  # JSON格式的图片URL列表


class PostCreate(PostBase):
    """创建帖子"""
    pass


class PostUpdate(BaseModel):
    """更新帖子"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    content: Optional[str] = Field(None, min_length=1)
    category: Optional[str] = Field(None, pattern="^(learning|campus|resource|qa|chat)$")
    tags: Optional[str] = None
    images: Optional[str] = None


class UserBrief(BaseModel):
    """用户简要信息"""
    id: int
    username: str
    nickname: Optional[str]
    avatar: Optional[str]
    
    class Config:
        from_attributes = True


class PostResponse(PostBase):
    """帖子响应"""
    id: int
    user_id: int
    view_count: int
    like_count: int
    comment_count: int
    is_pinned: bool
    is_essence: bool
    created_at: datetime
    updated_at: datetime
    
    user: UserBrief
    is_liked: bool = False  # 当前用户是否已点赞
    is_favorited: bool = False  # 当前用户是否已收藏
    
    class Config:
        from_attributes = True


class PostListResponse(BaseModel):
    """帖子列表响应"""
    posts: List[PostResponse]
    total: int
    page: int
    page_size: int


# ========== 评论相关 ==========

class CommentBase(BaseModel):
    """评论基础模型"""
    content: str = Field(..., min_length=1, max_length=500)
    parent_id: Optional[int] = None
    images: Optional[str] = None  # JSON格式的图片URL列表


class CommentCreate(CommentBase):
    """创建评论"""
    pass


class CommentResponse(CommentBase):
    """评论响应"""
    id: int
    post_id: int
    user_id: int
    like_count: int
    created_at: datetime
    
    user: UserBrief
    replies: List['CommentResponse'] = []
    is_liked: bool = False
    
    class Config:
        from_attributes = True


# ========== 用户社区信息 ==========

class UserCommunityStats(BaseModel):
    """用户社区统计"""
    total_posts: int
    total_comments: int
    total_likes: int
    total_favorites: int
    total_points: int
    follower_count: int
    following_count: int


class UserCommunityProfile(BaseModel):
    """用户社区主页"""
    user: UserBrief
    stats: UserCommunityStats
    is_following: bool = False  # 当前用户是否已关注
    recent_posts: List[PostResponse]


# ========== 其他 ==========

class CategoryStats(BaseModel):
    """分类统计"""
    category: str
    count: int
    label: str


class HotTopic(BaseModel):
    """热门话题"""
    tag: str
    count: int


# 用于循环引用
CommentResponse.model_rebuild()
