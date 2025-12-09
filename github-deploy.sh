#!/bin/bash

# GitHub 部署脚本
# 用于初始化 Git 仓库并推送到 GitHub

set -e

echo "🚀 GitHub 部署准备脚本"
echo ""

# 检查是否已经是 Git 仓库
if [ -d .git ]; then
    echo "✅ Git 仓库已存在"
else
    echo "📦 初始化 Git 仓库..."
    git init
    echo "✅ Git 仓库初始化完成"
fi

# 检查是否有 remote
if git remote | grep -q origin; then
    echo "✅ Git remote 已配置"
    echo "   Remote URL: $(git remote get-url origin)"
else
    echo ""
    echo "⚠️  请输入你的 GitHub 仓库地址（例如：https://github.com/username/repo.git）："
    read -r repo_url
    
    if [ -z "$repo_url" ]; then
        echo "❌ 仓库地址不能为空"
        exit 1
    fi
    
    git remote add origin "$repo_url"
    echo "✅ Remote 添加成功"
fi

# 添加所有文件
echo ""
echo "📝 添加文件到 Git..."
git add .

# 检查是否有改动
if git diff --cached --quiet; then
    echo "ℹ️  没有新的改动需要提交"
else
    echo "📝 提交改动..."
    git commit -m "Deploy: Add GitHub deployment configuration"
    echo "✅ 提交成功"
fi

# 询问是否推送
echo ""
echo "是否推送到 GitHub? (y/n)"
read -r response

if [ "$response" = "y" ]; then
    # 获取当前分支
    branch=$(git branch --show-current)
    
    if [ -z "$branch" ]; then
        branch="main"
        git branch -M main
    fi
    
    echo "📤 推送到分支: $branch"
    git push -u origin "$branch"
    echo ""
    echo "✅ 推送成功！"
    echo ""
    echo "📋 下一步操作："
    echo ""
    echo "1️⃣  部署后端到 Render.com："
    echo "   - 访问: https://render.com"
    echo "   - 创建 Web Service"
    echo "   - 连接 GitHub 仓库"
    echo "   - 配置环境变量（见 GITHUB_DEPLOY.md）"
    echo ""
    echo "2️⃣  启用 GitHub Pages："
    echo "   - 进入仓库 Settings → Pages"
    echo "   - Source: GitHub Actions"
    echo "   - 推送代码自动部署"
    echo ""
    echo "3️⃣  配置前端 API 地址："
    echo "   - 在 GitHub Settings → Secrets 添加 API_BASE_URL"
    echo "   - 值为你的后端地址（例如：https://xxx.onrender.com）"
    echo ""
    echo "📖 详细文档: GITHUB_DEPLOY.md"
else
    echo "⏸️  推送已取消"
    echo ""
    echo "💡 稍后可以手动推送："
    echo "   git push -u origin main"
fi

echo ""
echo "🎉 完成！"
