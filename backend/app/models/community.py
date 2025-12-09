"""
社区模块数据模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Table
from sqlalchemy.orm import relationship
from datetime import datetime, timezone, timedelta
from app.core.database import Base

# 东八区时区
TZ = timezone(timedelta(hours=8))

def get_local_time():
    """获取东八区当前时间"""
    return datetime.now(TZ)


class Post(Base):
    """帖子表"""
    __tablename__ = "posts"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, nullable=False)
    category = Column(String(50), nullable=False)  # learning, campus, resource, qa, chat
    tags = Column(String(200))  # 逗号分隔的标签
    images = Column(Text)  # JSON格式存储图片URL列表
    
    view_count = Column(Integer, default=0)
    like_count = Column(Integer, default=0)
    comment_count = Column(Integer, default=0)
    
    is_pinned = Column(Boolean, default=False)  # 是否置顶
    is_essence = Column(Boolean, default=False)  # 是否精华
    is_deleted = Column(Boolean, default=False)  # 软删除
    status = Column(String(20), default="approved")  # pending(待审核), approved(已通过), rejected(已拒绝)
    
    created_at = Column(DateTime, default=get_local_time)
    updated_at = Column(DateTime, default=get_local_time, onupdate=get_local_time)
    
    # 关系
    user = relationship("User", back_populates="posts")
    comments = relationship("Comment", back_populates="post", cascade="all, delete-orphan")
    likes = relationship("PostLike", back_populates="post", cascade="all, delete-orphan")
    favorites = relationship("PostFavorite", back_populates="post", cascade="all, delete-orphan")


class Comment(Base):
    """评论表"""
    __tablename__ = "comments"
    
    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    parent_id = Column(Integer, ForeignKey("comments.id"), nullable=True)  # 回复的评论ID
    content = Column(Text, nullable=False)
    images = Column(Text)  # JSON格式存储图片URL列表
    like_count = Column(Integer, default=0)
    is_deleted = Column(Boolean, default=False)
    
    created_at = Column(DateTime, default=get_local_time)
    
    # 关系
    post = relationship("Post", back_populates="comments")
    user = relationship("User", back_populates="comments")
    parent = relationship("Comment", remote_side=[id], backref="replies")


class PostLike(Base):
    """帖子点赞表"""
    __tablename__ = "post_likes"
    
    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=get_local_time)
    
    # 关系
    post = relationship("Post", back_populates="likes")
    user = relationship("User", back_populates="post_likes")


class PostFavorite(Base):
    """帖子收藏表"""
    __tablename__ = "post_favorites"
    
    id = Column(Integer, primary_key=True, index=True)
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=get_local_time)
    
    # 关系
    post = relationship("Post", back_populates="favorites")
    user = relationship("User", back_populates="post_favorites")


class Follow(Base):
    """关注表"""
    __tablename__ = "follows"
    
    id = Column(Integer, primary_key=True, index=True)
    follower_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # 关注者
    following_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # 被关注者
    created_at = Column(DateTime, default=get_local_time)
    
    # 关系
    follower = relationship("User", foreign_keys=[follower_id], backref="following")
    following = relationship("User", foreign_keys=[following_id], backref="followers")


class UserPoint(Base):
    """用户积分记录表"""
    __tablename__ = "user_points"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    points = Column(Integer, nullable=False)  # 积分变化（正数为增加，负数为减少）
    action_type = Column(String(50), nullable=False)  # post, like, comment等
    related_id = Column(Integer)  # 关联的帖子或评论ID
    description = Column(String(200))
    created_at = Column(DateTime, default=get_local_time)
    
    # 关系
    user = relationship("User", back_populates="points")


class Mention(Base):
    """@提及表"""
    __tablename__ = "mentions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # 被提及的用户
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=True)  # 在哪个帖子中被提及
    comment_id = Column(Integer, ForeignKey("comments.id"), nullable=True)  # 在哪个评论中被提及
    mentioned_by = Column(Integer, ForeignKey("users.id"), nullable=False)  # 提及者
    is_read = Column(Boolean, default=False)  # 是否已读
    created_at = Column(DateTime, default=get_local_time)
    
    # 关系
    user = relationship("User", foreign_keys=[user_id])
    post = relationship("Post", foreign_keys=[post_id])
    comment = relationship("Comment", foreign_keys=[comment_id])
    mentioner = relationship("User", foreign_keys=[mentioned_by])


class Notification(Base):
    """通知表"""
    __tablename__ = "notifications"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)  # 接收通知的用户
    type = Column(String(50), nullable=False)  # like, comment, follow, mention
    content = Column(String(500), nullable=False)  # 通知内容
    related_user_id = Column(Integer, ForeignKey("users.id"))  # 相关用户（如点赞者）
    post_id = Column(Integer, ForeignKey("posts.id"), nullable=True)
    comment_id = Column(Integer, ForeignKey("comments.id"), nullable=True)
    is_read = Column(Boolean, default=False)
    created_at = Column(DateTime, default=get_local_time)
    
    # 关系
    user = relationship("User", foreign_keys=[user_id])
    related_user = relationship("User", foreign_keys=[related_user_id])
    post = relationship("Post", foreign_keys=[post_id])
    comment = relationship("Comment", foreign_keys=[comment_id])
