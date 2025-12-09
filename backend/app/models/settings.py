"""
系统设置数据模型
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean
from app.core.database import Base


class SystemSetting(Base):
    """系统设置表 - 使用键值对存储"""
    __tablename__ = "system_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(100), unique=True, index=True, nullable=False)  # 设置键
    value = Column(Text, nullable=True)  # 设置值（JSON格式存储复杂数据）
    category = Column(String(50), default="basic")  # 分类: basic, learning, ai, storage
    description = Column(String(200), nullable=True)  # 描述
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)


# 默认设置配置
DEFAULT_SETTINGS = {
    # 基础设置
    "site_name": {"value": "智能学习系统", "category": "basic", "description": "系统名称"},
    "site_desc": {"value": "大学生个性化智能学习平台", "category": "basic", "description": "系统描述"},
    "allow_register": {"value": "true", "category": "basic", "description": "是否允许注册"},
    "email_verify": {"value": "false", "category": "basic", "description": "是否需要邮箱验证"},
    "default_avatar": {"value": "", "category": "basic", "description": "默认头像URL"},
    
    # 学习设置
    "daily_goal": {"value": "20", "category": "learning", "description": "每日学习目标"},
    "review_algorithm": {"value": "sm2", "category": "learning", "description": "复习算法"},
    "learn_modes": {"value": '["flashcard", "quiz"]', "category": "learning", "description": "学习模式"},
    "tts_engine": {"value": "native", "category": "learning", "description": "发音引擎"},
    
    # AI设置
    "ai_enabled": {"value": "true", "category": "ai", "description": "是否启用AI"},
    "ai_model": {"value": "deepseek-r1-250528", "category": "ai", "description": "AI模型"},
    "ai_api_key": {"value": "", "category": "ai", "description": "AI API密钥"},
    "ai_api_url": {"value": "https://ark.cn-beijing.volces.com/api/v3", "category": "ai", "description": "AI API地址"},
    "ai_daily_limit": {"value": "50", "category": "ai", "description": "每日AI使用限额"},
    
    # 存储设置
    "storage_type": {"value": "local", "category": "storage", "description": "存储类型"},
    "storage_path": {"value": "./static/uploads", "category": "storage", "description": "本地存储路径"},
    "max_file_size": {"value": "10", "category": "storage", "description": "最大文件大小(MB)"},
    "allowed_extensions": {"value": '["jpg", "jpeg", "png", "gif", "pdf", "doc", "docx"]', "category": "storage", "description": "允许的文件扩展名"},
}
