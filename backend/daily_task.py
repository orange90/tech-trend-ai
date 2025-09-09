#!/usr/bin/env python3
"""
GitHub Actions每日任务脚本
不依赖数据库，直接爬取、分析并输出结果
"""
import asyncio
import json
import logging
import os
from datetime import datetime
from typing import List, Dict, Any

# 配置日志
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# 模拟文章类
class MockArticle:
    def __init__(self, data: Dict[str, Any]):
        self.title = data.get('title', '')
        self.content = data.get('content', '')
        self.url = data.get('url', '')
        self.source_name = data.get('source_name', '')
        self.publish_time = datetime.now()
        self.created_at = datetime.now()

async def crawl_tech_news() -> List[Dict[str, Any]]:
    """简化版新闻爬取"""
    logger.info("开始爬取科技新闻...")
    
    try:
        # 导入爬虫
        from crawler.tech_crawler import TechCrawler
        
        # 配置多个源
        sources = [
            {
                'name': 'TechCrunch',
                'base_url': 'https://techcrunch.com/',
                'selectors': {}
            },
            {
                'name': '36Kr',
                'base_url': 'https://36kr.com/',
                'selectors': {}
            }
        ]
        
        all_articles = []
        
        for source_config in sources:
            try:
                crawler = TechCrawler(source_config)
                async with crawler:
                    articles = await crawler.crawl_articles()
                    all_articles.extend(articles[:10])  # 每个源取前10篇
                    logger.info(f"从{source_config['name']}获取到{len(articles)}篇文章")
            except Exception as e:
                logger.error(f"爬取{source_config['name']}失败: {e}")
                
        logger.info(f"总共爬取到{len(all_articles)}篇文章")
        return all_articles
        
    except ImportError as e:
        logger.warning(f"爬虫模块导入失败: {e}")
        # 返回模拟数据用于测试
        return [
            {
                'title': 'AI技术新突破：GPT-5即将发布',
                'content': '据可靠消息，OpenAI正在准备发布下一代语言模型GPT-5...',
                'url': 'https://example.com/news1',
                'source_name': 'TechNews',
                'tags': ['AI', '人工智能', 'GPT']
            },
            {
                'title': '苹果发布新一代M4芯片',
                'content': '苹果公司今日发布了基于3nm工艺的M4芯片...',
                'url': 'https://example.com/news2',
                'source_name': 'AppleNews',
                'tags': ['芯片', '苹果', 'M4']
            }
        ]

async def analyze_articles(articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """AI分析文章"""
    logger.info(f"开始分析{len(articles)}篇文章...")
    
    try:
        from ai.analyzer import ContentAnalyzer
        
        analyzer = ContentAnalyzer()
        analyzed_articles = []
        
        for i, article_data in enumerate(articles[:20]):  # 限制处理数量
            try:
                logger.info(f"分析第{i+1}篇文章: {article_data.get('title', '')[:50]}...")
                
                mock_article = MockArticle(article_data)
                analysis_result = await analyzer.analyze_article(mock_article)
                
                # 合并原始数据和分析结果
                enhanced_article = {**article_data, **analysis_result}
                analyzed_articles.append(enhanced_article)
                
            except Exception as e:
                logger.error(f"分析文章{i+1}失败: {e}")
                # 添加默认分析结果
                enhanced_article = {
                    **article_data,
                    'ai_score': 50.0,
                    'heat_score': 30.0,
                    'trend_score': 40.0,
                    'ai_summary': article_data.get('title', ''),
                    'topic_angles': [],
                    'related_keywords': article_data.get('tags', [])
                }
                analyzed_articles.append(enhanced_article)
        
        # 按AI评分排序
        analyzed_articles.sort(key=lambda x: x.get('ai_score', 0), reverse=True)
        logger.info(f"分析完成，共{len(analyzed_articles)}篇文章")
        
        return analyzed_articles
        
    except ImportError as e:
        logger.warning(f"AI分析模块导入失败: {e}")
        # 返回带有模拟分析的文章
        for article in articles:
            article.update({
                'ai_score': 60.0,
                'heat_score': 70.0,
                'trend_score': 50.0,
                'ai_summary': f"关于{article.get('title', '未知')}的重要科技新闻",
                'topic_angles': ['技术分析', '市场影响'],
                'related_keywords': article.get('tags', ['科技'])
            })
        return articles

async def generate_topics(articles: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    """生成选题建议"""
    logger.info("生成选题建议...")
    
    try:
        from ai.topic_generator import TopicGenerator
        
        generator = TopicGenerator()
        topics = await generator.generate_topics(
            articles[:10], 
            user_interests=['AI', '科技', '创新']
        )
        
        logger.info(f"生成了{len(topics)}个选题建议")
        return topics
        
    except ImportError as e:
        logger.warning(f"选题生成模块导入失败: {e}")
        # 基于文章标题生成简单选题
        topics = []
        for article in articles[:5]:
            title = article.get('title', '')
            topics.append({
                'title': f"深度解析：{title}的技术内幕",
                'angle': "技术分析角度",
                'outline': f"1. {title}背景介绍\n2. 技术细节分析\n3. 市场影响评估\n4. 未来发展趋势",
                'target_audience': '科技爱好者',
                'heat_prediction': 8,
                'source_articles': [title]
            })
        
        return topics

async def send_email_notification(results: Dict[str, Any]):
    """发送邮件通知"""
    try:
        from services.email_service import EmailService
        
        email_service = EmailService()
        
        # 准备邮件内容
        content = {
            'email_content': {
                'subject': f'TechTrend AI 每日科技热点汇总 - {results["date"]}',
                'articles': results['top_articles'],
                'topics': results['topics'],
                'user_interests': ['科技', 'AI']
            },
            'text_content': f"""每日科技热点汇总 - {results['date']}

📰 今日热点文章: {len(results['articles'])}篇
💡 生成选题建议: {len(results['topics'])}个
🔥 推荐文章: {len(results['top_articles'])}篇

访问完整结果: https://github.com/your-repo/actions
            """
        }
        
        # 发送给配置的邮箱
        admin_email = os.getenv('FROM_EMAIL')
        if admin_email:
            success = email_service.send_daily_digest(
                admin_email,
                '管理员',
                content
            )
            if success:
                logger.info("邮件通知发送成功")
            else:
                logger.error("邮件通知发送失败")
        else:
            logger.info("未配置邮箱，跳过邮件通知")
            
    except ImportError as e:
        logger.warning(f"邮件服务模块导入失败: {e}")
    except Exception as e:
        logger.error(f"发送邮件通知失败: {e}")

async def main():
    """主函数"""
    logger.info("🚀 开始执行每日科技热点任务")
    
    try:
        # 1. 爬取新闻
        articles = await crawl_tech_news()
        
        if not articles:
            logger.warning("未获取到任何文章，任务结束")
            return
        
        # 2. AI分析
        analyzed_articles = await analyze_articles(articles)
        
        # 3. 生成选题
        topics = await generate_topics(analyzed_articles)
        
        # 4. 准备结果
        results = {
            'date': datetime.now().strftime('%Y-%m-%d'),
            'timestamp': datetime.now().isoformat(),
            'total_articles': len(analyzed_articles),
            'articles': analyzed_articles,
            'top_articles': analyzed_articles[:10],  # 前10篇高质量文章
            'topics': topics,
            'summary': {
                'avg_ai_score': sum(a.get('ai_score', 0) for a in analyzed_articles) / len(analyzed_articles) if analyzed_articles else 0,
                'top_categories': ['AI', '芯片', '新能源'],
                'trending_keywords': []
            }
        }
        
        # 5. 保存结果
        with open('daily_results.json', 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        # 6. 发送通知
        await send_email_notification(results)
        
        # 7. 输出摘要
        logger.info("✅ 每日任务执行完成！")
        logger.info(f"�� 统计信息:")
        logger.info(f"  - 处理文章: {len(analyzed_articles)}篇")
        logger.info(f"  - 高质量文章: {len([a for a in analyzed_articles if a.get('ai_score', 0) > 70])}篇")
        logger.info(f"  - 生成选题: {len(topics)}个")
        logger.info(f"  - 平均AI评分: {results['summary']['avg_ai_score']:.1f}")
        
        # 在GitHub Actions中显示结果摘要
        print(f"::notice title=每日任务完成::处理了{len(analyzed_articles)}篇文章，生成{len(topics)}个选题建议")
        
    except Exception as e:
        logger.error(f"❌ 任务执行失败: {e}")
        print(f"::error title=任务失败::{e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())
