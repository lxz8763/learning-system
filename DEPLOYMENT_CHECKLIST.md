# 学习系统 - 快速部署检查清单

## ✅ 部署前检查

### 1. 本地测试
- [ ] 后端可以正常运行 (`cd backend && python main.py`)
- [ ] 前端可以正常访问 (`cd frontend && npm run dev`)
- [ ] 数据库文件存在且可访问
- [ ] API 接口正常工作

### 2. Docker 测试
- [ ] Docker 已安装 (`docker --version`)
- [ ] Docker Compose 已安装 (`docker-compose --version`)
- [ ] 本地 Docker 部署成功 (`./deploy.sh local`)
- [ ] 容器内服务正常 (访问 http://localhost)

### 3. 环境配置
- [ ] 复制 `.env.production` 为 `.env`
- [ ] 修改 `SECRET_KEY` 为强随机字符串
- [ ] 配置 API keys (OpenAI, SiliconFlow, Azure)
- [ ] 设置 `DEBUG=False`（生产环境）

### 4. 服务器准备
- [ ] 购买云服务器（推荐 2核4G）
- [ ] 配置安全组（开放 80, 443, 8000 端口）
- [ ] 服务器安装 Docker 和 Docker Compose
- [ ] 上传项目文件到服务器

### 5. 域名配置（可选）
- [ ] 购买域名
- [ ] 配置 DNS A 记录
- [ ] 申请 SSL 证书（Let's Encrypt）

## 🚀 快速部署命令

### 方式1: Docker Compose（推荐）
```bash
# 在服务器上
cd /path/to/system_app
cp .env.production .env
nano .env  # 编辑配置
./deploy.sh prod
```

### 方式2: 传统部署
```bash
# 后端
cd backend
python3.11 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn main:app --host 0.0.0.0 --port 8000

# 前端
cd frontend
npm install
npm run build
# 配置 Nginx 指向 dist 目录
```

## 📝 部署后验证

- [ ] 访问前端页面正常显示
- [ ] 用户注册/登录功能正常
- [ ] API 接口响应正常
- [ ] 文件上传功能正常
- [ ] 数据库读写正常
- [ ] 静态资源加载正常

## 🔧 常见问题

### 1. 容器无法启动
```bash
docker-compose logs backend
docker-compose logs frontend
```

### 2. 数据库权限问题
```bash
chmod 666 backend/learning_system.db
```

### 3. API 跨域问题
检查 `backend/app/core/config.py` 中的 `ALLOWED_ORIGINS`

### 4. 端口被占用
```bash
# 查看端口占用
sudo lsof -i :8000
sudo lsof -i :80

# 或修改 docker-compose.yml 中的端口映射
```

## 📊 监控和维护

### 查看日志
```bash
docker-compose logs -f
docker-compose logs backend
docker-compose logs frontend
```

### 重启服务
```bash
docker-compose restart
docker-compose restart backend
```

### 更新部署
```bash
git pull origin main
docker-compose down
docker-compose build
docker-compose up -d
```

### 备份数据
```bash
./backup.sh
# 或手动备份
cp backend/learning_system.db backup/db_$(date +%Y%m%d).db
```

## 💰 成本估算

### 最低成本（月付约 ¥50-100）
- 腾讯云轻量应用服务器 2核2G: ¥50/月
- 域名（可选）: ¥10-50/年
- **总计**: 约 ¥50-60/月

### 推荐配置（月付约 ¥100-200）
- 阿里云 ECS 2核4G: ¥100-150/月
- 域名 + SSL: ¥20-50/年
- CDN（可选）: ¥20-50/月
- **总计**: 约 ¥100-200/月

### 免费方案（功能受限）
- Vercel (前端) + Render/Railway (后端)
- 限制: 免费额度、冷启动、性能受限
- 适合: 演示、测试、个人使用

## 🎯 推荐部署方案

### 适合新手: Docker Compose
- ✅ 简单易用
- ✅ 一键部署
- ✅ 环境隔离
- ⚠️ 需要基本 Linux 知识

### 适合生产: 云平台 + Docker
- ✅ 稳定可靠
- ✅ 易于扩展
- ✅ 监控完善
- ⚠️ 成本较高

### 适合演示: PaaS 平台
- ✅ 零运维
- ✅ 自动扩展
- ⚠️ 功能受限
- ⚠️ 成本不可控

## 📞 获取帮助

部署遇到问题？
1. 查看详细部署文档: `deploy-guide.md`
2. 检查日志: `docker-compose logs`
3. 验证配置: 检查 `.env` 文件
4. 测试连接: `curl http://localhost:8000/api/docs`

## ⏭️ 下一步

部署成功后:
1. [ ] 配置定期备份 (crontab)
2. [ ] 设置监控告警
3. [ ] 优化性能（CDN、缓存）
4. [ ] 编写运维文档
5. [ ] 配置 CI/CD 自动部署
