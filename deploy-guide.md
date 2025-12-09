# 学习系统部署指南

本文档提供了多种部署方案，从简单到复杂，你可以根据实际需求选择。

## 方案一：使用 Docker Compose（推荐 - 最简单）

### 前提条件
- 安装 Docker 和 Docker Compose
- 有一台服务器（云服务器或本地服务器）

### 部署步骤

1. **准备服务器**
   ```bash
   # 安装 Docker（以 Ubuntu 为例）
   curl -fsSL https://get.docker.com | bash
   sudo usermod -aG docker $USER
   
   # 安装 Docker Compose
   sudo apt-get install docker-compose-plugin
   ```

2. **上传项目文件**
   ```bash
   # 在本地压缩项目（排除不必要的文件）
   tar -czf learning-system.tar.gz \
     --exclude=node_modules \
     --exclude=__pycache__ \
     --exclude=.git \
     system_app/
   
   # 上传到服务器
   scp learning-system.tar.gz user@your-server-ip:/home/user/
   
   # 在服务器上解压
   ssh user@your-server-ip
   tar -xzf learning-system.tar.gz
   cd system_app
   ```

3. **配置环境变量**
   ```bash
   # 复制并编辑生产环境配置
   cp .env.production .env
   nano .env  # 修改 API keys 等敏感信息
   ```

4. **启动服务**
   ```bash
   # 构建并启动
   docker-compose up -d
   
   # 查看日志
   docker-compose logs -f
   
   # 停止服务
   docker-compose down
   ```

5. **访问系统**
   - 前端: http://your-server-ip
   - 后端 API: http://your-server-ip:8000
   - API 文档: http://your-server-ip:8000/api/docs

### 更新部署
```bash
# 拉取最新代码或上传新文件后
docker-compose down
docker-compose build
docker-compose up -d
```

---

## 方案二：云平台部署（推荐用于生产环境）

### 2.1 使用阿里云/腾讯云

#### 购买服务器
1. 购买云服务器（ECS/CVM），推荐配置：
   - CPU: 2核
   - 内存: 4GB
   - 系统: Ubuntu 20.04+
   - 带宽: 5Mbps

2. 配置安全组规则：
   - 开放端口: 80, 443, 8000

#### 域名配置（可选但推荐）
1. 购买域名
2. 添加 DNS 解析记录：
   - A 记录: @ → 服务器IP
   - A 记录: www → 服务器IP

3. 配置 HTTPS（使用 Let's Encrypt）：
   ```bash
   # 安装 certbot
   sudo apt-get install certbot
   
   # 获取 SSL 证书
   sudo certbot certonly --standalone -d yourdomain.com -d www.yourdomain.com
   ```

### 2.2 使用 Vercel + Railway

#### 前端部署到 Vercel
```bash
# 安装 Vercel CLI
npm i -g vercel

# 登录并部署
cd frontend
vercel --prod
```

在 Vercel 设置中配置环境变量：
- `VITE_API_URL`: 后端 API 地址

#### 后端部署到 Railway
1. 访问 railway.app
2. 连接 GitHub 仓库
3. 选择 backend 目录
4. 配置环境变量（所有 .env 中的变量）
5. 自动部署

---

## 方案三：传统服务器部署

### 3.1 后端部署

1. **安装 Python 环境**
   ```bash
   sudo apt-get update
   sudo apt-get install python3.11 python3.11-venv python3-pip
   ```

2. **配置后端**
   ```bash
   cd backend
   python3.11 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```

3. **使用 Supervisor 管理进程**
   ```bash
   sudo apt-get install supervisor
   ```
   
   创建配置文件 `/etc/supervisor/conf.d/learning-system.conf`:
   ```ini
   [program:learning-system-backend]
   directory=/home/user/system_app/backend
   command=/home/user/system_app/backend/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
   user=www-data
   autostart=true
   autorestart=true
   stderr_logfile=/var/log/learning-system/backend.err.log
   stdout_logfile=/var/log/learning-system/backend.out.log
   ```
   
   启动服务:
   ```bash
   sudo supervisorctl reread
   sudo supervisorctl update
   sudo supervisorctl start learning-system-backend
   ```

### 3.2 前端部署

1. **构建前端**
   ```bash
   cd frontend
   npm install
   npm run build
   ```

2. **安装 Nginx**
   ```bash
   sudo apt-get install nginx
   ```

3. **配置 Nginx**
   创建配置文件 `/etc/nginx/sites-available/learning-system`:
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;
       
       # 前端静态文件
       location / {
           root /home/user/system_app/frontend/dist;
           try_files $uri $uri/ /index.html;
       }
       
       # API 代理
       location /api {
           proxy_pass http://localhost:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
       }
       
       # 静态资源
       location /static {
           alias /home/user/system_app/backend/static;
       }
       
       location /uploads {
           alias /home/user/system_app/backend/uploads;
       }
   }
   ```
   
   启用站点:
   ```bash
   sudo ln -s /etc/nginx/sites-available/learning-system /etc/nginx/sites-enabled/
   sudo nginx -t
   sudo systemctl restart nginx
   ```

---

## 方案四：使用 PaaS 平台（最简单，但可能有费用）

### 4.1 使用 Render.com（免费额度）

1. 注册 Render 账号
2. 创建 Web Service：
   - 前端: 选择 "Static Site"，构建命令 `npm run build`，发布目录 `dist`
   - 后端: 选择 "Web Service"，启动命令 `uvicorn main:app --host 0.0.0.0 --port $PORT`

### 4.2 使用 Fly.io

```bash
# 安装 flyctl
curl -L https://fly.io/install.sh | sh

# 部署后端
cd backend
fly launch

# 部署前端
cd frontend
fly launch
```

---

## 生产环境优化建议

### 1. 数据库迁移
生产环境建议使用 PostgreSQL 或 MySQL：

```python
# backend/app/core/config.py
DATABASE_URL: str = "postgresql://user:password@localhost/learning_system"
```

安装对应的驱动：
```bash
pip install psycopg2-binary  # PostgreSQL
# 或
pip install pymysql  # MySQL
```

### 2. 配置 Redis 缓存
```bash
docker run -d -p 6379:6379 redis:alpine
```

### 3. 启用 HTTPS
使用 Certbot 获取免费 SSL 证书：
```bash
sudo certbot --nginx -d yourdomain.com
```

### 4. 配置环境变量
**重要**: 生产环境必须修改以下配置：
- `SECRET_KEY`: 使用强随机字符串
- `DEBUG`: 设置为 False
- API Keys: 配置真实的 API 密钥

### 5. 监控和日志
- 使用 Sentry 进行错误监控
- 配置日志轮转
- 设置监控告警

### 6. 备份策略
```bash
# 定期备份数据库
0 2 * * * sqlite3 /path/to/learning_system.db ".backup '/backup/db_$(date +\%Y\%m\%d).db'"
```

### 7. 性能优化
- 开启 Nginx gzip 压缩
- 配置静态资源 CDN
- 使用 Redis 缓存热点数据
- 数据库查询优化和索引

---

## 快速开始（推荐新手）

如果你是第一次部署，推荐按以下步骤：

1. **在本地测试 Docker 部署**
   ```bash
   docker-compose up
   ```
   访问 http://localhost 确认一切正常

2. **购买云服务器**（阿里云/腾讯云学生机即可）

3. **上传并部署**
   ```bash
   # 在服务器上
   git clone your-repo
   cd system_app
   cp .env.production .env
   # 编辑 .env 填入真实的 API keys
   docker-compose up -d
   ```

4. **配置域名**（可选）
   - 购买域名
   - 添加 A 记录指向服务器 IP
   - 配置 SSL 证书

---

## 故障排查

### 容器无法启动
```bash
docker-compose logs backend
docker-compose logs frontend
```

### 数据库连接失败
检查数据库文件路径和权限

### API 请求失败
检查 CORS 配置和环境变量

### 静态文件 404
检查 volumes 挂载和 Nginx 配置

---

## 成本估算

### 最低成本方案（每月约 ￥50-100）
- 云服务器: 腾讯云/阿里云学生机或轻量应用服务器
- 域名: ￥10-50/年

### 推荐方案（每月约 ￥100-300）
- 云服务器: 2核4G
- 域名 + SSL证书
- CDN 加速

### 免费方案（有限制）
- Vercel（前端） + Railway/Render（后端）
- 免费额度够个人使用

---

## 下一步

部署成功后，建议：
1. 配置自动备份
2. 设置监控告警
3. 准备应急预案
4. 编写运维文档
5. 配置 CI/CD 自动部署

有问题随时询问！
