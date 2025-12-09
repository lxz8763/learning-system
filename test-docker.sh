#!/bin/bash

# 本地 Docker 测试脚本
# 使用方法: ./test-docker.sh

echo "🧪 开始本地 Docker 测试..."

# 检查 Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker 未安装"
    exit 1
fi

# 构建镜像
echo "🔨 构建镜像..."
docker-compose build

# 启动服务
echo "▶️  启动服务..."
docker-compose up -d

# 等待服务就绪
echo "⏳ 等待服务启动..."
sleep 10

# 测试后端
echo "🧪 测试后端 API..."
if curl -s http://localhost:8000/api/docs > /dev/null; then
    echo "✅ 后端 API 正常"
else
    echo "❌ 后端 API 异常"
    docker-compose logs backend
    exit 1
fi

# 测试前端
echo "🧪 测试前端..."
if curl -s http://localhost > /dev/null; then
    echo "✅ 前端正常"
else
    echo "❌ 前端异常"
    docker-compose logs frontend
    exit 1
fi

echo ""
echo "✅ 所有测试通过!"
echo ""
echo "📱 访问地址:"
echo "   前端: http://localhost"
echo "   后端 API 文档: http://localhost:8000/api/docs"
echo ""
echo "按 Ctrl+C 停止，然后运行 'docker-compose down' 清理"
echo ""

# 显示日志
docker-compose logs -f
