#!/bin/bash

# 学习系统部署脚本
# 使用方法: ./deploy.sh [local|prod]

set -e

MODE=${1:-local}

echo "🚀 开始部署学习系统 (模式: $MODE)"

# 检查 Docker 是否安装
if ! command -v docker &> /dev/null; then
    echo "❌ Docker 未安装，请先安装 Docker"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose 未安装，请先安装 Docker Compose"
    exit 1
fi

# 检查环境变量文件
if [ "$MODE" = "prod" ] && [ ! -f .env ]; then
    echo "⚠️  生产环境需要 .env 文件"
    if [ -f .env.production ]; then
        echo "📝 发现 .env.production，是否复制为 .env? (y/n)"
        read -r response
        if [ "$response" = "y" ]; then
            cp .env.production .env
            echo "✅ 已创建 .env 文件，请编辑并填入真实的 API keys"
            echo "按任意键继续..."
            read -r
        else
            exit 1
        fi
    else
        echo "❌ 请先创建 .env 文件"
        exit 1
    fi
fi

# 停止旧容器
echo "🛑 停止旧容器..."
docker-compose down 2>/dev/null || true

# 构建镜像
echo "🔨 构建 Docker 镜像..."
docker-compose build

# 启动服务
echo "▶️  启动服务..."
docker-compose up -d

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 5

# 检查服务状态
echo "📊 检查服务状态..."
docker-compose ps

# 显示日志
echo ""
echo "✅ 部署完成!"
echo ""
echo "📱 访问地址:"
echo "   前端: http://localhost"
echo "   后端: http://localhost:8000"
echo "   API文档: http://localhost:8000/api/docs"
echo ""
echo "📝 查看日志: docker-compose logs -f"
echo "🛑 停止服务: docker-compose down"
echo ""

# 询问是否查看日志
echo "是否查看实时日志? (y/n)"
read -r response
if [ "$response" = "y" ]; then
    docker-compose logs -f
fi
