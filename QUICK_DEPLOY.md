# 🚀 学习系统部署 - 快速指南

> 5分钟了解如何将系统部署到网络

## 📌 部署文件总览

我已经为你创建了完整的部署配置，包括：

### 核心文件 ⭐
1. **docker-compose.yml** - Docker 编排配置（最重要）
2. **deploy.sh** - 一键部署脚本
3. **.env.production** - 生产环境配置模板
4. **deploy-guide.md** - 详细部署指南（60+ 种场景）

### 配置文件
- `backend/Dockerfile` - 后端容器配置
- `frontend/Dockerfile` - 前端容器配置
- `frontend/nginx.conf` - Nginx 基础配置
- `nginx-production.conf` - 完整 Nginx 配置（含 HTTPS）

### 工具脚本
- `test-docker.sh` - 本地测试脚本
- `backup.sh` - 数据备份脚本

### 文档
- `DEPLOYMENT_CHECKLIST.md` - 部署检查清单
- `README_DEPLOYMENT.md` - 部署文件说明

---

## 🎯 三种主要部署方式

### 方式1: Docker Compose（⭐ 最推荐新手）

**成本**: ¥50-100/月  
**难度**: ⭐⭐  
**时间**: 10-30分钟

```bash
# 1. 购买云服务器（阿里云/腾讯云）
# 推荐配置: 2核2G，Ubuntu 20.04

# 2. 安装 Docker
curl -fsSL https://get.docker.com | bash

# 3. 上传项目到服务器
scp -r system_app user@server-ip:/home/user/

# 4. SSH 登录服务器
ssh user@server-ip
cd /home/user/system_app

# 5. 配置环境
cp .env.production .env
nano .env  # 修改 SECRET_KEY 和 API keys

# 6. 一键部署！
./deploy.sh prod

# 完成！访问 http://your-server-ip
```

**优点**:
- ✅ 简单易用，一键部署
- ✅ 环境隔离，不会污染系统
- ✅ 易于更新和回滚
- ✅ 跨平台，适用于任何支持 Docker 的系统

**适合**: 新手、快速上线、生产环境

---

### 方式2: 云平台 PaaS（最简单但有限制）

**成本**: 免费-¥50/月  
**难度**: ⭐  
**时间**: 5-15分钟

#### Vercel (前端) + Render (后端)

**前端部署 (Vercel)**:
```bash
cd frontend
npm i -g vercel
vercel --prod
# 跟随提示完成配置
```

**后端部署 (Render.com)**:
1. 注册 https://render.com
2. 创建 Web Service
3. 连接 GitHub 仓库
4. 选择 backend 目录
5. 设置启动命令: `uvicorn main:app --host 0.0.0.0 --port $PORT`
6. 配置环境变量（复制 .env 内容）

**优点**:
- ✅ 零运维，自动扩展
- ✅ 免费额度够用
- ✅ 自动 HTTPS
- ✅ 全球 CDN

**缺点**:
- ⚠️ 免费版有限制（冷启动、带宽）
- ⚠️ SQLite 数据可能丢失（需改用 PostgreSQL）

**适合**: 演示、测试、个人项目

---

### 方式3: 传统服务器部署（完全掌控）

**成本**: ¥30-100/月  
**难度**: ⭐⭐⭐⭐  
**时间**: 30-60分钟

```bash
# 后端
cd backend
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000 &

# 前端
cd frontend
npm install
npm run build

# 安装并配置 Nginx
sudo apt-get install nginx
sudo cp nginx-production.conf /etc/nginx/sites-available/learning-system
sudo ln -s /etc/nginx/sites-available/learning-system /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

**优点**:
- ✅ 完全控制
- ✅ 性能最优
- ✅ 成本可控

**缺点**:
- ⚠️ 需要运维知识
- ⚠️ 需要手动维护

**适合**: 有经验的开发者、需要完全控制

---

## 💰 成本对比

| 方案 | 服务器 | 域名 | 其他 | 合计/月 |
|------|--------|------|------|---------|
| 腾讯云学生机 | ¥10 | - | - | **¥10** |
| 阿里云轻量 | ¥50 | ¥3 | - | **¥53** |
| 标准云服务器 | ¥100 | ¥3 | CDN ¥20 | **¥123** |
| Vercel+Render | ¥0 | - | - | **免费** |

---

## ⚡ 超快速部署（5分钟上线）

### 前提条件
- ✅ 有一台云服务器（或者本地电脑）
- ✅ 安装了 Docker

### 步骤

```bash
# 1. 克隆或上传项目
cd /path/to/system_app

# 2. 配置（修改敏感信息）
cp .env.production .env
# 编辑 .env，至少修改 SECRET_KEY

# 3. 启动（就这么简单！）
docker-compose up -d

# 4. 检查
docker-compose ps
docker-compose logs -f

# 完成！
```

访问: `http://your-server-ip`

---

## 🔒 必须修改的安全配置

在 `.env` 文件中：

```bash
# ⚠️ 必须修改！使用随机字符串
SECRET_KEY=请-改-成-随-机-字-符-串-至-少-32-位

# 如果要用 AI 功能，配置真实的 API key
OPENAI_API_KEY=sk-your-real-api-key
SILICONFLOW_API_KEY=sk-your-real-api-key

# 如果要用语音功能
AZURE_SPEECH_KEY=your-azure-key
```

生成随机 SECRET_KEY:
```bash
python -c "import secrets; print(secrets.token_urlsafe(32))"
```

---

## ✅ 部署后检查

```bash
# 1. 检查容器状态
docker-compose ps
# 应该看到 backend 和 frontend 都是 Up 状态

# 2. 检查后端
curl http://localhost:8000/api/docs
# 应该返回 HTML（API 文档页面）

# 3. 检查前端
curl http://localhost
# 应该返回 HTML（前端页面）

# 4. 查看日志
docker-compose logs backend
docker-compose logs frontend
```

---

## 🛠️ 常用维护命令

```bash
# 查看状态
docker-compose ps

# 查看日志
docker-compose logs -f

# 重启服务
docker-compose restart

# 停止服务
docker-compose down

# 更新部署
git pull  # 或上传新文件
docker-compose down
docker-compose build
docker-compose up -d

# 备份数据
./backup.sh
```

---

## 🌐 配置域名（可选）

### 1. 购买域名
- 阿里云: https://wanwang.aliyun.com/
- 腾讯云: https://dnspod.cloud.tencent.com/

### 2. 添加 DNS 解析
```
类型: A
主机记录: @
记录值: your-server-ip
```

### 3. 配置 HTTPS（免费）
```bash
# 安装 Certbot
sudo apt-get install certbot

# 获取证书
sudo certbot certonly --standalone -d yourdomain.com

# 使用完整的 Nginx 配置
sudo cp nginx-production.conf /etc/nginx/sites-available/learning-system
# 修改配置中的域名
sudo nginx -t
sudo systemctl reload nginx
```

---

## 📞 遇到问题？

### 容器启动失败
```bash
docker-compose logs backend
# 查看详细错误信息
```

### 端口被占用
```bash
# 修改 docker-compose.yml 中的端口
ports:
  - "8080:80"  # 改用 8080 端口
```

### 数据库问题
```bash
# 确保数据库文件存在
ls -lh backend/learning_system.db

# 检查权限
chmod 666 backend/learning_system.db
```

### 无法访问
```bash
# 检查防火墙
sudo ufw status
sudo ufw allow 80
sudo ufw allow 8000

# 检查云服务器安全组
# 需要在云服务商控制台开放端口
```

---

## 📚 详细文档

- **完整指南**: [deploy-guide.md](deploy-guide.md) - 60+ 页详细教程
- **检查清单**: [DEPLOYMENT_CHECKLIST.md](DEPLOYMENT_CHECKLIST.md)
- **文件说明**: [README_DEPLOYMENT.md](README_DEPLOYMENT.md)

---

## 🎓 推荐学习路径

### 第一次部署（新手）
1. ✅ 阅读本文档（你正在看）
2. ✅ 本地运行 `./test-docker.sh` 测试
3. ✅ 购买最便宜的云服务器（¥10-50/月）
4. ✅ 按照"超快速部署"步骤操作
5. ✅ 成功访问系统

### 进阶配置
1. ✅ 购买域名
2. ✅ 配置 HTTPS
3. ✅ 设置自动备份
4. ✅ 配置监控告警

### 生产级部署
1. ✅ 迁移到 PostgreSQL
2. ✅ 配置 Redis 缓存
3. ✅ 使用 CDN 加速
4. ✅ 配置 CI/CD
5. ✅ 负载均衡和高可用

---

## 🎉 总结

**最推荐方案**: Docker Compose
- 简单、可靠、易维护
- 成本低（¥50-100/月）
- 适合 90% 的场景

**核心步骤**:
1. 购买云服务器
2. 安装 Docker
3. 上传项目
4. 配置 .env
5. 运行 `./deploy.sh prod`

**5分钟上线，就是这么简单！** 🚀

有问题随时查看详细文档或提问。祝部署顺利！
