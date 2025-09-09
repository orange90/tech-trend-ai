#!/bin/bash

# TechTrend AI 启动脚本

set -e

echo "🚀 正在启动 TechTrend AI..."

# 检查Docker是否安装
if ! command -v docker &> /dev/null; then
    echo "❌ 错误: Docker 未安装，请先安装 Docker"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ 错误: Docker Compose 未安装，请先安装 Docker Compose"
    exit 1
fi

# 检查环境配置文件
if [ ! -f ".env" ]; then
    echo "📝 创建环境配置文件..."
    cat > .env << EOF
# 数据库配置
DATABASE_URL=postgresql://postgres:password@db:5432/techtrend_db

# Redis配置
REDIS_URL=redis://redis:6379

# OpenAI API配置 (请填写您的API密钥)
OPENAI_API_KEY=your_openai_api_key_here
OPENAI_MODEL=gpt-3.5-turbo

# 邮件服务配置 (请填写您的邮件服务配置)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
FROM_EMAIL=your_email@gmail.com

# 短信服务配置 (可选，填写阿里云配置)
ALIYUN_ACCESS_KEY_ID=your_access_key_id
ALIYUN_ACCESS_KEY_SECRET=your_access_key_secret
SMS_SIGN_NAME=your_sms_sign

# JWT配置
SECRET_KEY=$(openssl rand -base64 32)
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# 应用配置
APP_NAME=TechTrend AI
APP_VERSION=1.0.0
DEBUG=True

# Celery配置
CELERY_BROKER_URL=redis://redis:6379/0
CELERY_RESULT_BACKEND=redis://redis:6379/0

# 爬虫配置
CRAWLER_USER_AGENT=TechTrendAI/1.0
CRAWLER_DELAY=1
CRAWLER_CONCURRENT_REQUESTS=8

# 推送配置
DEFAULT_PUSH_TIME=08:00
MAX_DAILY_PUSH_COUNT=3
DEFAULT_CONTENT_COUNT=10

# 前端配置
NEXT_PUBLIC_API_URL=http://localhost:8000
EOF
    
    echo "✅ 已创建 .env 文件，请根据需要修改配置"
    echo "⚠️  重要: 请填写 OpenAI API 密钥和邮件服务配置"
fi

# 停止已存在的容器
echo "🛑 停止现有服务..."
docker-compose down

# 构建并启动服务
echo "🔨 构建并启动服务..."
docker-compose up --build -d

# 等待服务启动
echo "⏳ 等待服务启动..."
sleep 30

# 初始化数据
echo "📊 初始化数据..."
docker-compose exec backend python init_data.py

# 显示服务状态
echo "📈 检查服务状态..."
docker-compose ps

echo ""
echo "🎉 TechTrend AI 启动完成！"
echo ""
echo "📱 服务地址："
echo "  前端应用: http://localhost:3000"
echo "  后端API: http://localhost:8000"
echo "  API文档: http://localhost:8000/docs"
echo "  数据库: localhost:5432"
echo "  Redis: localhost:6379"
echo ""
echo "🔧 管理命令："
echo "  查看日志: docker-compose logs -f [service_name]"
echo "  停止服务: docker-compose down"
echo "  重启服务: docker-compose restart [service_name]"
echo "  查看状态: docker-compose ps"
echo ""
echo "⚠️  注意事项："
echo "  1. 请确保在 .env 文件中配置正确的 OpenAI API 密钥"
echo "  2. 请配置邮件服务以启用推送功能"
echo "  3. 首次使用需要注册账户并配置个人偏好"
echo "  4. 系统会自动开始爬取和分析内容"
echo ""
