# 学习系统 - GitHub 部署指南

## 🎯 部署方案概览

GitHub 部署有以下几种方案：

### 方案一：GitHub Pages + 免费后端服务（推荐）
- **前端**: GitHub Pages（免费）
- **后端**: Render.com 或 Railway.app（免费额度）
- **成本**: 免费
- **难度**: ⭐⭐
- **适合**: 演示、个人使用

### 方案二：GitHub Actions 自动部署到服务器
- **前端**: 自动构建并推送到服务器
- **后端**: 自动部署到云服务器
- **成本**: 服务器费用（¥50-100/月）
- **难度**: ⭐⭐⭐
- **适合**: 生产环境

---

## 🚀 方案一：GitHub Pages + 免费后端（最简单）

### 步骤 1：准备 Git 仓库

```bash
# 在项目根目录
cd /Users/liuxiaozhou/system_app

# 初始化 Git（如果还没有）
git init

# 添加 .gitignore
cat > .gitignore << 'EOF'
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
venv/
ENV/
*.egg-info/
dist/
build/

# Node
node_modules/
npm-debug.log*
.pnpm-debug.log*

# Environment
.env
.env.local
.env.production

# Database
*.db
*.db.backup

# Uploads
uploads/
static/avatars/

# IDE
.vscode/
.idea/
*.swp

# OS
.DS_Store
Thumbs.db

# Logs
*.log
EOF

# 添加文件
git add .
git commit -m "Initial commit: Learning System"

# 关联 GitHub 仓库（替换为你的仓库地址）
# git remote add origin https://github.com/yourusername/learning-system.git
# git push -u origin main
```

### 步骤 2：部署后端到 Render.com

1. **访问 Render.com 并注册**
   - 网址: https://render.com
   - 使用 GitHub 账号登录

2. **创建新的 Web Service**
   - 点击 "New +" → "Web Service"
   - 连接你的 GitHub 仓库
   - 选择 `learning-system` 仓库

3. **配置服务**
   ```
   Name: learning-system-backend
   Region: Singapore (离中国最近)
   Branch: main
   Root Directory: backend
   Runtime: Python 3
   Build Command: pip install -r requirements.txt
   Start Command: uvicorn main:app --host 0.0.0.0 --port $PORT
   ```

4. **配置环境变量**
   点击 "Environment" 添加：
   ```
   DATABASE_URL=sqlite:////opt/render/project/data/learning_system.db
   SECRET_KEY=<生成一个随机密钥>
   DEBUG=False
   OPENAI_API_KEY=<你的API密钥>
   SILICONFLOW_API_KEY=<你的API密钥>
   AZURE_SPEECH_KEY=<你的Azure密钥>
   ALLOWED_ORIGINS=["https://yourusername.github.io"]
   ```

5. **选择免费计划**
   - Instance Type: Free
   - 点击 "Create Web Service"

6. **等待部署完成**
   - 部署完成后会得到一个 URL，类似：
   - `https://learning-system-backend.onrender.com`

### 步骤 3：部署前端到 GitHub Pages

1. **修改前端 API 配置**

创建 `frontend/.env.production`:
```bash
VITE_API_BASE_URL=https://learning-system-backend.onrender.com
```

2. **配置 GitHub Pages 工作流**

文件已创建：`.github/workflows/github-pages.yml`

3. **启用 GitHub Pages**
   - 进入 GitHub 仓库
   - Settings → Pages
   - Source: GitHub Actions

4. **推送代码触发部署**
```bash
git add .
git commit -m "Add GitHub Pages deployment"
git push origin main
```

5. **访问网站**
   - 部署完成后访问：
   - `https://yourusername.github.io/learning-system/`

---

## 🚀 方案二：GitHub Actions 自动部署到服务器

### 前提条件
- 有一台云服务器
- 服务器已安装 Docker 和 Docker Compose

### 步骤 1：配置服务器

```bash
# SSH 登录服务器
ssh user@your-server-ip

# 安装 Docker
curl -fsSL https://get.docker.com | bash

# 克隆仓库
git clone https://github.com/yourusername/learning-system.git
cd learning-system

# 配置环境变量
cp .env.production .env
nano .env
```

### 步骤 2：配置 GitHub Secrets

在 GitHub 仓库中设置 Secrets：
- Settings → Secrets and variables → Actions → New repository secret

添加以下 secrets：
```
SERVER_HOST=your-server-ip
SERVER_USER=your-username
SSH_PRIVATE_KEY=<你的 SSH 私钥>
```

生成 SSH 密钥（如果没有）：
```bash
ssh-keygen -t ed25519 -C "github-actions"
# 将公钥添加到服务器的 ~/.ssh/authorized_keys
# 将私钥内容复制到 GitHub Secrets 的 SSH_PRIVATE_KEY
```

### 步骤 3：推送代码自动部署

文件已创建：`.github/workflows/deploy.yml`

每次推送到 main 分支时会自动：
1. 运行测试
2. 构建前端
3. SSH 到服务器
4. 拉取最新代码
5. 重新构建并启动 Docker 容器

```bash
git add .
git commit -m "Update code"
git push origin main  # 自动触发部署
```

---

## 🌐 方案三：Vercel + Railway（推荐用于快速演示）

### 部署前端到 Vercel

1. **安装 Vercel CLI**
```bash
npm i -g vercel
```

2. **部署前端**
```bash
cd frontend
vercel --prod
```

3. **配置**
   - Build Command: `npm run build`
   - Output Directory: `dist`
   - Install Command: `npm install`

4. **配置环境变量**
   在 Vercel Dashboard 中添加：
   ```
   VITE_API_BASE_URL=<后端URL>
   ```

### 部署后端到 Railway

1. **访问 Railway.app**
   - https://railway.app
   - 使用 GitHub 登录

2. **创建新项目**
   - New Project → Deploy from GitHub repo
   - 选择你的仓库

3. **配置**
   - Root Directory: `backend`
   - Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`

4. **添加环境变量**
   ```
   DATABASE_URL=<Railway 会自动提供 PostgreSQL>
   SECRET_KEY=<随机密钥>
   DEBUG=False
   ```

5. **启用 PostgreSQL**
   - 点击 "New" → "Database" → "PostgreSQL"
   - Railway 会自动设置 DATABASE_URL

**注意**: 需要修改后端使用 PostgreSQL：
```bash
pip install psycopg2-binary
```

---

## 📋 完整部署检查清单

### ✅ 准备工作
- [ ] 代码推送到 GitHub
- [ ] 创建 `.gitignore` 排除敏感文件
- [ ] 准备 API keys（OpenAI、Azure 等）

### ✅ 后端部署
- [ ] 选择后端平台（Render/Railway/服务器）
- [ ] 配置环境变量
- [ ] 配置数据库（SQLite/PostgreSQL）
- [ ] 测试后端 API

### ✅ 前端部署
- [ ] 配置 API 地址
- [ ] 选择部署平台（GitHub Pages/Vercel）
- [ ] 配置构建命令
- [ ] 测试前端访问

### ✅ 域名配置（可选）
- [ ] 购买域名
- [ ] 配置 DNS
- [ ] 配置 HTTPS

---

## 🎯 推荐方案对比

| 方案 | 前端 | 后端 | 成本 | 难度 | 推荐度 |
|------|------|------|------|------|--------|
| **GitHub Pages + Render** | GitHub Pages | Render.com | 免费 | ⭐⭐ | ⭐⭐⭐⭐⭐ |
| **Vercel + Railway** | Vercel | Railway | 免费 | ⭐ | ⭐⭐⭐⭐ |
| **GitHub Actions + 服务器** | 自部署 | 云服务器 | ¥50/月 | ⭐⭐⭐ | ⭐⭐⭐⭐ |
| **全部 GitHub Pages** | GitHub Pages | 不支持 | N/A | N/A | ❌ |

**注意**: GitHub Pages 只能托管静态网站，不能运行后端服务。

---

## 🔧 常见问题

### Q: GitHub Pages 可以运行后端吗？
A: 不能。GitHub Pages 只能托管静态 HTML/CSS/JS，需要配合其他平台部署后端。

### Q: Render/Railway 免费额度够用吗？
A: 个人使用、演示够用。免费版有限制：
- Render: 750小时/月（自动休眠）
- Railway: $5 额度/月

### Q: 如何避免免费服务休眠？
A: 
1. 使用定时任务 ping 服务
2. 升级到付费版
3. 使用云服务器

### Q: 数据会丢失吗？
A: 
- Render: 免费版数据可能丢失，建议用 PostgreSQL
- Railway: 提供持久化存储
- 建议：定期备份数据库

---

## 🚀 快速开始（最简单）

推荐：**GitHub Pages + Render**

```bash
# 1. 推送代码到 GitHub
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/yourusername/learning-system.git
git push -u origin main

# 2. 部署后端到 Render.com
# 访问 https://render.com
# 按照上面的步骤 2 操作

# 3. 启用 GitHub Pages
# 在仓库 Settings → Pages 中启用
# 推送代码自动部署

# 4. 访问
# 前端: https://yourusername.github.io/learning-system/
# 后端: https://learning-system-backend.onrender.com
```

---

## 📞 需要帮助？

- 📖 查看对应平台的官方文档
- 🔍 检查 GitHub Actions 日志
- 💬 提交 Issue

**祝你部署顺利！** 🎉
