# 📚 大学生个性化智能学习系统

一个基于 **Vue 3 + FastAPI** 的全栈智能学习平台，集成了单词记忆、学习笔记、复习计划等功能，并采用 SM2 间隔重复算法和 AI 辅助学习。

## ✨ 功能特性

### 🎯 核心功能
- **用户认证** - 注册、登录、JWT 令牌认证
- **单词学习** - 词库管理、SM2 记忆算法、自适应复习
- **错词本** - 自动记录错误单词，强化复习
- **学习笔记** - 课程笔记管理、AI 自动总结
- **计划本** - Todo List 待办事项管理
- **每日打卡** - 学习激励机制、连续打卡统计
- **数据统计** - 学习趋势图表、掌握度分析

### 🤖 智能功能
- **SM2 间隔重复算法** - 科学安排复习时间
- **智能推荐** - 基于薄弱点的学习内容推荐
- **AI 总结** - 大模型生成笔记摘要和复习要点
- **学习行为预测** - 机器学习预测学习完成率

## 🛠️ 技术栈

### 前端
- Vue 3 + Composition API
- Vite - 构建工具
- Pinia - 状态管理
- Vue Router - 路由管理
- Element Plus - UI 组件库
- ECharts - 数据可视化
- Axios - HTTP 客户端

### 后端
- FastAPI - Web 框架
- SQLAlchemy - ORM
- Pydantic - 数据验证
- JWT - 身份认证
- SQLite/MySQL - 数据库

### 算法
- SM2 间隔重复算法
- 优先级调度算法
- 协同过滤推荐算法

## 📁 项目结构

```
system_app/
├── frontend/                 # 前端项目
│   ├── src/
│   │   ├── api/             # API 请求
│   │   ├── layouts/         # 布局组件
│   │   ├── router/          # 路由配置
│   │   ├── store/           # 状态管理
│   │   ├── styles/          # 样式文件
│   │   └── views/           # 页面组件
│   ├── package.json
│   └── vite.config.js
│
├── backend/                  # 后端项目
│   ├── app/
│   │   ├── api/             # API 路由
│   │   ├── algorithms/      # 算法模块
│   │   │   ├── sm2.py       # SM2 记忆算法
│   │   │   ├── scheduler.py # 复习调度
│   │   │   └── recommend.py # 推荐算法
│   │   ├── core/            # 核心配置
│   │   ├── models/          # 数据模型
│   │   ├── schemas/         # Pydantic Schema
│   │   ├── services/        # 业务服务
│   │   └── utils/           # 工具函数
│   ├── main.py              # 应用入口
│   ├── requirements.txt
│   └── .env.example
│
├── docs/                     # 项目文档
│   └── database.md          # 数据库设计
│
└── README.md
```

## 🚀 快速开始

### 环境要求
- Python 3.9+
- Node.js 18+
- npm 或 yarn

### 后端启动

```bash
# 进入后端目录
cd backend

# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # macOS/Linux
# venv\Scripts\activate  # Windows

# 安装依赖
pip install -r requirements.txt

# 配置环境变量
cp .env.example .env
# 编辑 .env 文件，配置数据库和 API 密钥

# 启动服务
uvicorn main:app --reload --port 8000
```

后端 API 文档：http://localhost:8000/api/docs

### 前端启动

```bash
# 进入前端目录
cd frontend

# 安装依赖
npm install

# 启动开发服务器
npm run dev
```

前端访问地址：http://localhost:5173

## 📖 API 接口

| 模块 | 接口 | 方法 | 描述 |
|------|------|------|------|
| 认证 | `/api/auth/register` | POST | 用户注册 |
| 认证 | `/api/auth/login` | POST | 用户登录 |
| 用户 | `/api/users/me` | GET | 获取当前用户 |
| 单词 | `/api/words` | GET | 获取单词列表 |
| 单词 | `/api/words/today-review` | GET | 获取今日复习单词 |
| 单词 | `/api/words/review` | POST | 复习单词 |
| 学习 | `/api/learning/daily-task` | GET | 获取每日任务 |
| 学习 | `/api/learning/check-in` | POST | 每日打卡 |
| 学习 | `/api/learning/todos` | GET/POST | 待办事项 |
| 笔记 | `/api/notes` | GET/POST | 笔记管理 |
| 统计 | `/api/stats/overview` | GET | 学习概览 |

## 🧮 核心算法

### SM2 间隔重复算法

```python
def sm2_algorithm(quality, repetitions, ease_factor, interval):
    """
    quality: 回答质量 (0-5)
    - 5: 完美回答
    - 3: 正确但有困难
    - 0: 完全不记得
    """
    if quality >= 3:  # 记住了
        if repetitions == 0:
            interval = 1
        elif repetitions == 1:
            interval = 6
        else:
            interval = round(interval * ease_factor)
        repetitions += 1
    else:  # 忘记了，重置
        repetitions = 0
        interval = 1
    
    # 更新难度因子
    ease_factor = ease_factor + (0.1 - (5 - quality) * (0.08 + (5 - quality) * 0.02))
    ease_factor = max(1.3, ease_factor)
    
    return repetitions, ease_factor, interval
```

## 📊 数据库设计

详见 [docs/database.md](docs/database.md)

## 🔜 后续计划

- [ ] 课表 PDF 识别与解析
- [ ] 知识图谱可视化
- [ ] 学习行为预测模型
- [ ] 移动端适配
- [ ] 社区功能（学习小组）

## 🚀 部署上线

### 快速部署（Docker Compose - 推荐）

```bash
# 1. 配置环境变量
cp .env.production .env
nano .env  # 修改 API keys 等配置

# 2. 一键部署
./deploy.sh prod

# 3. 访问系统
# 前端: http://your-server-ip
# 后端: http://your-server-ip:8000
```

### GitHub 部署（免费方案）⭐

**前端**: GitHub Pages（免费）  
**后端**: Render.com 或 Railway（免费额度）

```bash
# 1. 推送到 GitHub
./github-deploy.sh

# 2. 部署后端到 Render.com
# 访问 https://render.com 按照提示操作

# 3. 启用 GitHub Pages
# 仓库 Settings → Pages → Source: GitHub Actions

# 4. 访问网站
# https://你的用户名.github.io/仓库名/
```

### 部署文档

- 🌐 [GitHub 部署指南](GITHUB_DEPLOY.md) - 免费部署到 GitHub ⭐
- 📖 [完整部署指南](deploy-guide.md) - 多种部署方案详解
- ✅ [部署检查清单](DEPLOYMENT_CHECKLIST.md) - 部署前后检查事项
- 📋 [部署文件说明](README_DEPLOYMENT.md) - 配置文件详细说明
- ⚡ [快速部署](QUICK_DEPLOY.md) - 5分钟快速入门

### 部署方案对比

| 方案 | 前端 | 后端 | 成本 | 难度 | 推荐度 |
|------|------|------|------|------|--------|
| **GitHub Pages + Render** ⭐ | GitHub Pages | Render.com | 免费 | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Docker Compose** | 自部署 | 自部署 | ¥50-100/月 | ⭐⭐ | ⭐⭐⭐⭐ |
| **Vercel + Railway** | Vercel | Railway | 免费 | ⭐ | ⭐⭐⭐⭐ |
| 云平台部署 | 云服务器 | 云服务器 | ¥100-300/月 | ⭐⭐⭐ | ⭐⭐⭐ |
| 传统部署 | Nginx | Systemd | ¥30-100/月 | ⭐⭐⭐⭐ | ⭐⭐⭐ |

更多详细信息请查看对应的部署文档。

## 📄 开源协议

MIT License

## 👨‍💻 作者

信息系统分析与设计课程项目
