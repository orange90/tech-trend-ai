# 每日科技热点结果

此目录存储GitHub Actions每日自动执行的科技热点分析结果。

## 文件说明

- `YYYY-MM-DD.json`: 每日的完整分析结果
- 包含爬取的文章、AI分析结果、选题建议等

## 结果结构

```json
{
  "date": "2024-01-01",
  "timestamp": "2024-01-01T08:00:00",
  "total_articles": 25,
  "articles": [...],
  "top_articles": [...],
  "topics": [...],
  "summary": {
    "avg_ai_score": 68.5,
    "top_categories": ["AI", "芯片", "新能源"],
    "trending_keywords": [...]
  }
}
```

## 使用说明

1. 每日结果会自动保存到此目录
2. 可以通过GitHub Actions页面查看执行日志
3. 结果文件可以用于进一步的数据分析
