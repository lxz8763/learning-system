"""
FastAPI 应用主入口
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
import os

from app.core.config import settings
from app.core.database import init_db
from app.api import auth, users, words, learning, notes, stats, admin, ai_advisor, english
from app.api import english_admin, document_assistant, programming, programming_admin, games, community, community_admin

# 创建 FastAPI 应用实例
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="大学生个性化智能学习系统 API",
    docs_url="/api/docs",
    redoc_url="/api/redoc"
)

# 配置 CORS 中间件
# 生产环境应该配置具体的域名
allowed_origins = settings.ALLOWED_ORIGINS if hasattr(settings, 'ALLOWED_ORIGINS') else [
    "http://localhost:5173",
    "http://localhost:3000",
    "http://localhost"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 确保静态文件目录存在
os.makedirs("static/avatars", exist_ok=True)
os.makedirs("uploads/community", exist_ok=True)

# 挂载静态文件目录
app.mount("/static", StaticFiles(directory="static"), name="static")
app.mount("/uploads", StaticFiles(directory="uploads"), name="uploads")


@app.on_event("startup")
async def startup_event():
    """应用启动时执行"""
    init_db()
    print(f"🚀 {settings.APP_NAME} 启动成功!")


@app.get("/", tags=["Root"])
async def root():
    """根路径"""
    return {
        "message": f"欢迎使用{settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "docs": "/api/docs"
    }


@app.get("/health", tags=["Health"])
async def health_check():
    """健康检查接口"""
    return {"status": "healthy"}


# 注册路由
app.include_router(auth.router, prefix="/api/auth", tags=["认证"])
app.include_router(users.router, prefix="/api/users", tags=["用户"])
app.include_router(words.router, prefix="/api/words", tags=["单词"])
app.include_router(learning.router, prefix="/api/learning", tags=["学习"])
app.include_router(notes.router, prefix="/api/notes", tags=["笔记"])
app.include_router(stats.router, prefix="/api/stats", tags=["统计"])
app.include_router(admin.router, prefix="/api", tags=["管理员"])
app.include_router(ai_advisor.router, prefix="/api", tags=["AI顾问"])
app.include_router(english.router, prefix="/api/english", tags=["英语学习"])
app.include_router(english_admin.router, tags=["英语管理后台"])
app.include_router(document_assistant.router, prefix="/api/documents", tags=["资料助手"])
app.include_router(programming.router, prefix="/api/programming", tags=["编程学习"])
app.include_router(programming_admin.router, prefix="/api/admin/programming", tags=["编程管理"])
app.include_router(games.router, prefix="/api/games", tags=["学习间歇室"])
app.include_router(community.router, prefix="/api", tags=["社区交流"])
app.include_router(community_admin.router, prefix="/api", tags=["社区管理"])


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
