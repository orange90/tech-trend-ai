#!/bin/bash

# GitHub Actions 快速设置脚本

echo "🚀 设置GitHub Actions自动任务..."

# 检查必要文件是否存在
if [ ! -f ".github/workflows/daily-crawl.yml" ]; then
    echo "❌ 错误：GitHub Actions工作流文件未找到"
    echo "请确保在tech-trend-ai目录下运行此脚本"
    exit 1
fi

echo "✅ GitHub Actions工作流配置文件已就绪"

# 创建示例环境文件
cat > .env.github-actions << 'ENV_EOF'
# GitHub Actions 环境变量示例
# 请在GitHub仓库的Secrets中配置以下变量：

# 必需配置：
# OPENAI_API_KEY=your_openai_api_key_here

# 可选配置（邮件通知）：
# SMTP_HOST=smtp.gmail.com
# SMTP_PORT=587
# SMTP_USER=your_email@gmail.com  
# SMTP_PASSWORD=your_app_password
# FROM_EMAIL=your_email@gmail.com
ENV_EOF

echo "✅ 示例环境配置文件已创建: .env.github-actions"

# 显示Git状态
echo ""
echo "📋 当前Git状态："
git status --porcelain 2>/dev/null || echo "尚未初始化Git仓库"

echo ""
echo "🎯 接下来的步骤："
echo ""
echo "1️⃣ 推送代码到GitHub："
echo "   git add ."
echo "   git commit -m 'Add GitHub Actions daily task'"
echo "   git remote add origin https://github.com/your-username/tech-trend-ai.git"
echo "   git push -u origin main"
echo ""
echo "2️⃣ 在GitHub仓库中配置Secrets："
echo "   Settings > Secrets and variables > Actions"
echo "   添加 OPENAI_API_KEY 等必要配置"
echo ""
echo "3️⃣ 测试GitHub Actions："
echo "   Actions > Daily Tech News Crawl > Run workflow"
echo ""
echo "4️⃣ 查看结果："
echo "   - Actions页面查看执行日志"
echo "   - results/目录查看每日结果"
echo "   - 邮箱接收通知（如已配置）"
echo ""
echo "📚 详细说明请参考: GitHub-Actions-配置指南.md"
echo ""
echo "🎉 GitHub Actions自动任务设置完成！"
