# 部署文件说明

本目录包含了将学习系统部署到生产环境所需的所有配置文件。

## 📁 文件清单

### Docker 相关
- `Dockerfile` (backend/frontend) - Docker 镜像构建文件
- `docker-compose.yml` - Docker Compose 编排配置
- `.dockerignore` - Docker 构建时忽略的文件

### 配置文件
- `.env.production` - 生产环境配置模板
- `nginx.conf` (frontend) - Nginx 基础配置
- `nginx-production.conf` - Nginx 完整配置（含 HTTPS）

### 脚本
- `deploy.sh` - 一键部署脚本 ⭐
- `test-docker.sh` - 本地 Docker 测试脚本
- `backup.sh` - 数据备份脚本

### 服务配置
- `learning-system.service` - Systemd 服务配置
- `.github/workflows/deploy.yml` - GitHub Actions CI/CD

### 文档
- `deploy-guide.md` - 详细部署指南 📖
- `DEPLOYMENT_CHECKLIST.md` - 部署检查清单 ✅
- `README_DEPLOYMENT.md` - 本文件

## 🚀 快速开始

### 1. 本地测试（推荐第一步）

```bash
# 确保 Docker 已安装
docker --version
docker-compose --version

# 运行测试
./test-docker.sh
```

访问 http://localhost 查看效果

### 2. 服务器部署

#### 准备工作
1. 购买云服务器（阿里云/腾讯云）
2. 配置安全组（开放端口 80, 443, 8000）
3. 安装 Docker 和 Docker Compose

#### 部署步骤

```bash
# 1. 上传项目到服务器
scp -r system_app user@your-server-ip:/home/user/

# 2. SSH 登录服务器
ssh user@your-server-ip

# 3. 进入项目目录
cd /home/user/system_app

# 4. 配置环境变量
cp .env.production .env
nano .env  # 修改配置

# 5. 执行部署
./deploy.sh prod
```

## 📋 部署检查清单

### ✅ 部署前
- [ ] 阅读 `deploy-guide.md`
- [ ] 本地 Docker 测试通过
- [ ] 准备好云服务器
- [ ] 配置 `.env` 文件
- [ ] 修改敏感配置（SECRET_KEY, API keys）

### ✅ 部署中
- [ ] 上传项目文件
- [ ] 安装 Docker 环境
- [ ] 构建并启动容器
- [ ] 检查服务状态

### ✅ 部署后
- [ ] 访问前端页面
- [ ] 测试 API 接口
- [ ] 验证功能正常
- [ ] 配置监控和备份

## 🛠️ 常用命令

### Docker Compose
```bash
# 启动服务
docker-compose up -d

# 查看状态
docker-compose ps

# 查看日志
docker-compose logs -f

# 重启服务
docker-compose restart

# 停止服务
docker-compose down

# 重新构建
docker-compose build
docker-compose up -d
```

### 维护操作
```bash
# 备份数据库
./backup.sh

# 查看容器内部
docker-compose exec backend bash
docker-compose exec frontend sh

# 清理无用镜像
docker system prune -a
```

## 🌐 不同部署方案对比

| 方案 | 难度 | 成本 | 适用场景 |
|------|------|------|----------|
| Docker Compose | ⭐⭐ | ¥50-100/月 | **推荐新手** |
| 云平台（阿里云/腾讯云） | ⭐⭐⭐ | ¥100-300/月 | 生产环境 |
| PaaS（Vercel/Railway） | ⭐ | 免费-¥50/月 | 演示/测试 |
| VPS + 手动部署 | ⭐⭐⭐⭐ | ¥30-100/月 | 高级用户 |

## 📖 详细文档

- **完整部署指南**: `deploy-guide.md`
- **部署检查清单**: `DEPLOYMENT_CHECKLIST.md`
- **系统介绍**: `系统简介.md`
- **完整文档**: `系统完整介绍文档.md`

## 🔧 故障排查

### 容器启动失败
```bash
# 查看详细日志
docker-compose logs backend
docker-compose logs frontend

# 检查端口占用
sudo lsof -i :80
sudo lsof -i :8000
```

### API 请求失败
```bash
# 检查后端容器
docker-compose exec backend curl http://localhost:8000/api/docs

# 检查环境变量
docker-compose exec backend env | grep DATABASE_URL
```

### 数据库问题
```bash
# 检查数据库文件
ls -lh backend/learning_system.db

# 进入容器检查
docker-compose exec backend ls -lh /app/data/
```

## 🎯 推荐部署流程

### 新手推荐
1. ✅ 本地运行 `./test-docker.sh` 验证
2. ✅ 购买云服务器（腾讯云学生机即可）
3. ✅ 上传项目并执行 `./deploy.sh prod`
4. ✅ 访问服务器 IP 测试

### 进阶用户
1. ✅ 购买域名并配置 DNS
2. ✅ 申请 SSL 证书（Let's Encrypt）
3. ✅ 使用 `nginx-production.conf` 配置 HTTPS
4. ✅ 配置自动备份和监控

### 专业团队
1. ✅ 配置 CI/CD（GitHub Actions）
2. ✅ 使用 PostgreSQL 替代 SQLite
3. ✅ 配置 Redis 缓存
4. ✅ CDN 加速静态资源
5. ✅ 负载均衡和高可用

## 💡 最佳实践

### 安全
- ✅ 修改默认 SECRET_KEY
- ✅ 使用强密码
- ✅ 定期更新依赖
- ✅ 配置防火墙
- ✅ 启用 HTTPS

### 性能
- ✅ 启用 Gzip 压缩
- ✅ 配置静态资源缓存
- ✅ 使用 CDN
- ✅ 数据库查询优化
- ✅ 使用 Redis 缓存

### 运维
- ✅ 定期备份数据
- ✅ 监控服务状态
- ✅ 记录错误日志
- ✅ 制定应急预案
- ✅ 文档化运维流程

## 📞 获取帮助

遇到问题？

1. 📖 查看 `deploy-guide.md` 详细文档
2. 🔍 检查日志 `docker-compose logs`
3. 🧪 运行 `./test-docker.sh` 本地测试
4. 💬 提交 Issue 或咨询

## 🎓 学习资源

- [Docker 官方文档](https://docs.docker.com/)
- [Docker Compose 文档](https://docs.docker.com/compose/)
- [Nginx 配置指南](https://nginx.org/en/docs/)
- [Let's Encrypt 证书申请](https://letsencrypt.org/)
- [阿里云服务器](https://www.aliyun.com/)
- [腾讯云服务器](https://cloud.tencent.com/)

---

祝部署顺利！🎉
