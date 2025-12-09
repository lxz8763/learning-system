"""
应用配置模块
"""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """应用配置类"""
    
    # 应用基本配置
    APP_NAME: str = "智能学习系统"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True
    
    # 数据库配置 - 支持环境变量覆盖
    DATABASE_URL: str = "sqlite:////Users/liuxiaozhou/system_app/backend/learning_system.db"
    
    # JWT 配置
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    
    # CORS 配置 - 允许的源
    ALLOWED_ORIGINS: list = ["http://localhost:5173", "http://localhost:3000", "http://localhost"]
    
    # Redis 配置（可选）
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    
    # AI API 配置
    OPENAI_API_KEY: Optional[str] = None
    OPENAI_BASE_URL: Optional[str] = None
    SILICONFLOW_API_KEY: Optional[str] = None
    
    # Azure 语音服务配置
    AZURE_SPEECH_KEY: Optional[str] = None
    AZURE_SPEECH_REGION: str = "eastasia"
    
    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"  # 忽略额外的环境变量


# 创建全局配置实例
settings = Settings()
