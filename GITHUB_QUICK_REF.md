# GitHub 部署快速参考

## 🎯 核心命令

```bash
# 1. 推送到 GitHub（自动化脚本）
./github-deploy.sh

# 2. 手动 Git 操作
git init
git add .
git commit -m "Deploy to GitHub"
git remote add origin https://github.com/username/repo.git
git push -u origin main
```

## 📋 部署清单

### ✅ 前置准备
- [ ] 创建 GitHub 账号
- [ ] 创建新仓库（public 或 private）
- [ ] 准备 API keys（OpenAI、Azure 等）

### ✅ 后端部署（Render.com）
- [ ] 访问 https://render.com
- [ ] 创建 Web Service
- [ ] 连接 GitHub 仓库
- [ ] 配置环境变量
- [ ] 等待部署完成
- [ ] 记录后端 URL

### ✅ 前端部署（GitHub Pages）
- [ ] 更新 `frontend/.env.production` 中的 API 地址
- [ ] 提交并推送代码
- [ ] 启用 GitHub Pages（Settings → Pages）
- [ ] 等待 Actions 完成
- [ ] 访问网站验证

## 🔧 Render.com 配置速查

```
Name: learning-system-backend
Region: Singapore
Branch: main
Root Directory: backend
Runtime: Python 3
Build Command: pip install -r requirements.txt
Start Command: uvicorn main:app --host 0.0.0.0 --port $PORT
Instance Type: Free
```

### 环境变量
```
SECRET_KEY=<使用 python -c "import secrets; print(secrets.token_urlsafe(32))" 生成>
DEBUG=False
DATABASE_URL=sqlite:////opt/render/project/data/learning_system.db
OPENAI_API_KEY=<你的密钥>
SILICONFLOW_API_KEY=<你的密钥>
AZURE_SPEECH_KEY=<你的密钥>
AZURE_SPEECH_REGION=eastasia
ALLOWED_ORIGINS=["https://yourusername.github.io"]
```

## 🌐 访问地址

```
前端: https://yourusername.github.io/repo-name/
后端: https://your-app-name.onrender.com
API文档: https://your-app-name.onrender.com/api/docs
```

## 🔥 常见问题速查

### 问题：前端无法访问后端
**解决**：
1. 检查 `frontend/.env.production` 的 API 地址
2. 检查后端 CORS 配置
3. 打开浏览器开发者工具查看错误

### 问题：GitHub Pages 404
**解决**：
1. 确认 Settings → Pages 已启用
2. 检查 Actions 是否成功（仓库 Actions 标签）
3. 检查 `vite.config.js` 的 base 配置

### 问题：Render 服务休眠
**解决**：
1. 免费版 15 分钟无访问会休眠
2. 首次访问等待 30-60 秒
3. 考虑升级到付费版或使用定时 ping

### 问题：CORS 错误
**解决**：
在 Render 环境变量中添加：
```
ALLOWED_ORIGINS=["https://yourusername.github.io"]
```

## 💡 优化建议

### 前端优化
- [ ] 启用 CDN 加速
- [ ] 压缩图片资源
- [ ] 启用浏览器缓存

### 后端优化
- [ ] 迁移到 PostgreSQL（更可靠）
- [ ] 添加 Redis 缓存
- [ ] 升级到付费版（避免休眠）

### 安全优化
- [ ] 定期更新依赖
- [ ] 使用环境变量管理密钥
- [ ] 启用 HTTPS（自动）
- [ ] 设置强密码策略

## 📞 获取帮助

- 📖 完整文档：`GITHUB_DEPLOY.md`
- 🔍 检查日志：GitHub Actions 或 Render Dashboard
- 💬 提交 Issue

## ⏱️ 预计时间

- 推送代码：2 分钟
- 后端部署：5-10 分钟
- 前端部署：3-5 分钟
- **总计**：10-20 分钟

---

**快速开始**：运行 `./github-deploy.sh` 即可开始部署！
