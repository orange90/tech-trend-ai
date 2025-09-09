# GitHub Actions 自动任务配置指南

## 📋 功能说明

GitHub Actions将每天自动执行以下任务：
1. 🕷️ 爬取国内外主流科技网站热点新闻
2. 🧠 使用AI分析内容质量和热度
3. ✨ 生成个性化选题建议
4. 📧 发送邮件通知（可选）
5. 💾 保存结果到仓库

## 🚀 配置步骤

### 1. 上传代码到GitHub

```bash
# 初始化Git仓库
cd tech-trend-ai
git init
git add .
git commit -m "Initial commit"

# 创建GitHub仓库并推送
git remote add origin https://github.com/your-username/tech-trend-ai.git
git push -u origin main
```

### 2. 配置GitHub Secrets

在GitHub仓库页面，进入 `Settings > Secrets and variables > Actions`，添加以下Secrets：

#### 必需配置：
- `OPENAI_API_KEY`: OpenAI API密钥（必填）

#### 可选配置（邮件通知）：
- `SMTP_HOST`: SMTP服务器（如：smtp.gmail.com）
- `SMTP_PORT`: SMTP端口（如：587）
- `SMTP_USER`: 邮箱用户名
- `SMTP_PASSWORD`: 邮箱密码/应用专用密码
- `FROM_EMAIL`: 发件人邮箱

### 3. 手动触发测试

在GitHub仓库页面：
1. 进入 `Actions` 选项卡
2. 选择 `Daily Tech News Crawl` 工作流
3. 点击 `Run workflow` 按钮进行测试

## ⏰ 执行时间

- **自动执行**: 每天 UTC 8:00（北京时间 16:00）
- **手动执行**: 随时可以手动触发
- **执行时长**: 约5-10分钟

## 📊 查看结果

### 1. GitHub Actions页面
- 查看执行日志和状态
- 下载执行结果文件

### 2. 仓库results目录
- 每日结果会自动提交到 `results/` 目录
- 文件名格式：`YYYY-MM-DD.json`

### 3. 邮件通知（如已配置）
- 每日摘要邮件
- 包含热点文章和选题建议

## 🔧 自定义配置

### 修改执行时间
编辑 `.github/workflows/daily-crawl.yml`：

```yaml
on:
  schedule:
    - cron: '0 0 * * *'  # 每天UTC 0点执行
    # 或者
    - cron: '0 12 * * *' # 每天UTC 12点执行
```

### 修改处理数量
编辑 `backend/daily_task.py`：

```python
# 修改这些数值
articles = await crawler.crawl_articles()[:20]  # 爬取数量
analyzed_articles = await analyze_articles(articles[:15])  # 分析数量
topics = await generator.generate_topics(articles[:10])  # 选题数量
```

## 📈 监控和维护

### 查看执行状态
```bash
# 在GitHub Actions页面查看：
# ✅ 成功 - 绿色对勾
# ❌ 失败 - 红色叉号  
# 🟡 进行中 - 黄色圆圈
```

### 常见问题处理

1. **OpenAI API限制**
   - 检查API余额和使用限制
   - 可临时禁用AI分析继续爬取

2. **爬虫被拒绝**
   - 调整延迟时间
   - 更换User-Agent
   - 添加重试机制

3. **邮件发送失败**
   - 检查SMTP配置
   - 确认邮箱服务状态

## 💡 扩展功能

### 添加新的数据源
在 `daily_task.py` 中添加：

```python
sources.append({
    'name': 'NewSource',
    'base_url': 'https://newsource.com/',
    'selectors': {}
})
```

### 集成其他通知方式
- Slack通知
- 微信通知
- Telegram通知

### 数据分析
- 热点趋势分析
- 关键词统计
- 内容质量趋势

## 🎯 使用场景

1. **内容创作者**: 每日获取热点选题
2. **科技媒体**: 跟踪行业动态
3. **投资分析**: 发现投资机会
4. **个人学习**: 了解科技趋势

## 📞 支持

- 查看GitHub Actions执行日志排查问题
- 参考项目主README文档
- 提交GitHub Issues获取帮助

---

🎉 配置完成后，您将拥有一个完全自动化的科技热点监控系统！
