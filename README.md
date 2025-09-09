# TechTrend AI - 智能科技热点选题推送工具

基于AI技术的智能科技资讯聚合与个性化推送工具，帮助用户每日获取精准的科技热点选题。

## ✨ 功能特性

- 🤖 **智能数据采集**: 自动抓取国内外主流科技网站热点资讯
- 🧠 **AI内容分析**: 利用大语言模型分析筛选热点内容
- 🎯 **个性化推荐**: 基于用户偏好和行为的智能推荐算法
- ✨ **选题生成**: 自动生成多角度选题建议和内容大纲
- 📧 **多样推送**: 支持邮件和短信推送
- ⚙️ **灵活配置**: 丰富的个性化设置选项

## 🏗️ 技术架构

- **后端**: FastAPI + PostgreSQL + Redis + Celery
- **前端**: React + Next.js + TypeScript + Tailwind CSS
- **AI**: OpenAI GPT API
- **数据处理**: Pandas + Scikit-learn
- **爬虫**: 自定义异步爬虫系统
- **部署**: Docker + Docker Compose
- **任务调度**: Celery + Redis
- **反向代理**: Nginx

## 🚀 快速开始

### 方案一：GitHub Actions自动任务（推荐新用户）
**无需本地部署，完全免费的云端自动化方案**

```bash
# 1. 克隆并上传到GitHub
git clone <repository-url>
cd tech-trend-ai
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/your-username/tech-trend-ai.git
git push -u origin main

# 2. 一键设置GitHub Actions
./setup-github-actions.sh
```

**特点：**
- ✅ 每天自动执行，无需维护
- ✅ 每月2000分钟免费额度
- ✅ 结果自动保存到仓库
- ✅ 支持邮件通知

**配置步骤：**
1. 在GitHub仓库Settings中配置`OPENAI_API_KEY`
2. 可选配置邮件服务密钥
3. 每天UTC 8:00自动执行，支持手动触发

详见：[GitHub Actions配置指南](./GitHub-Actions-配置指南.md)

### 方案二：完整本地部署

#### 一键部署
```bash
# 克隆项目
git clone <repository-url>
cd tech-trend-ai

# 一键启动（推荐）
./start.sh
```

脚本将自动完成环境配置、服务启动和数据初始化。

### 访问服务
## 📋 系统要求

### 硬件要求
- CPU: 2核心以上
- 内存: 4GB以上（推荐8GB）
- 存储: 20GB以上
- 网络: 稳定的互联网连接

### 软件要求
- Docker 20.10.0+
- Docker Compose 2.0.0+
- 操作系统: Linux/macOS/Windows 10+

## ⚙️ 配置说明

### 必需配置
```bash
# OpenAI API (必填)
OPENAI_API_KEY=your_openai_api_key

# 邮件服务 (必填)
SMTP_HOST=smtp.gmail.com
SMTP_USER=your_email@gmail.com
SMTP_PASSWORD=your_app_password
```

### 可选配置
```bash
# 短信服务 (可选)
ALIYUN_ACCESS_KEY_ID=your_key
ALIYUN_ACCESS_KEY_SECRET=your_secret

# 应用配置
DEBUG=False
CRAWLER_DELAY=2
```

## 📊 支持的数据源

### 国内科技媒体
- 36氪 (36kr.com)
- 虎嗅 (huxiu.com)
- 钛媒体 (tmtpost.com)
- 雷锋网 (leiphone.com)
- IT之家 (ithome.com)

### 国外科技媒体
- TechCrunch
- The Verge
- Ars Technica
- Wired
- MIT Technology Review

### 内容分类
- 人工智能
- 区块链
- 新能源
- 芯片半导体
- 生物技术
- 硬件设备
- 软件应用
- 云计算
- 5G通信
- 物联网

## 🔧 运维管理

### 查看服务状态
```bash
docker-compose ps
```

### 查看日志
```bash
# 查看所有服务日志
docker-compose logs -f

# 查看特定服务日志
docker-compose logs -f backend
```

### 重启服务
```bash
# 重启特定服务
docker-compose restart backend

# 重启所有服务
docker-compose restart
```

### 数据备份
```bash
# 备份数据库
docker-compose exec db pg_dump -U postgres techtrend_db > backup.sql
```

## 📚 文档

- [部署指南](./部署指南.md) - 详细的部署和配置说明
- [用户指南](./用户指南.md) - 完整的使用说明
- [API文档](http://localhost:8000/docs) - 自动生成的API文档

## 🎯 适用场景

- **科技媒体从业者**: 获取行业热点选题
- **内容创作者**: 发现创作灵感和素材
- **产品经理**: 跟踪技术发展趋势
- **投资分析师**: 识别投资机会
- **科技爱好者**: 获取个性化科技资讯

## 🔥 核心功能演示

### 智能推荐
系统基于用户兴趣、阅读历史和内容质量进行智能推荐，确保每日推送的内容都是高价值的。

### AI选题生成
为每个热点自动生成多个创作角度：
- 技术分析角度
- 市场影响角度
- 用户体验角度
- 投资价值角度

### 个性化推送
支持邮件和短信两种推送方式，内容包括：
- 精选热点文章
- AI生成的选题建议
- 推荐理由说明
- 快速访问链接

## 🐛 故障排除

### 常见问题
1. **端口占用**: 修改docker-compose.yml中的端口映射
2. **OpenAI API限制**: 检查API密钥和账户余额
3. **邮件发送失败**: 确认SMTP配置和邮箱设置
4. **爬虫被封**: 增加延迟或更换User-Agent

### 调试模式
```bash
# 开启调试模式
echo "DEBUG=True" >> .env
docker-compose restart backend
```

## 🤝 贡献指南

欢迎提交Issue和Pull Request来帮助改进项目：

1. Fork 项目
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建Pull Request

## 📝 更新日志

### v1.0.0 (2024-01-01)
- ✅ 完整的后端API系统
- ✅ 智能爬虫和AI分析
- ✅ 个性化推荐算法
- ✅ 邮件推送服务
- ✅ Web管理界面
- ✅ Docker一键部署

## 📞 技术支持

如遇到问题，请：
1. 查看[部署指南](./部署指南.md)和[用户指南](./用户指南.md)
2. 搜索现有的GitHub Issues
3. 提交新的Issue并提供详细信息

## 📄 开源协议

本项目采用 MIT 协议开源 - 详见 [LICENSE](LICENSE) 文件

## 🙏 致谢

感谢以下开源项目：
- FastAPI - 现代化的Python Web框架
- React - 用户界面构建库
- OpenAI - AI能力支持
- Docker - 容器化部署
- PostgreSQL - 数据库存储
- Redis - 缓存和队列

---

⭐ 如果这个项目对您有帮助，请给我们一个Star！
