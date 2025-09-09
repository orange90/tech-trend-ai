"""
爬虫相关后台任务
"""
import asyncio
from typing import List
from celery import current_task
from sqlalchemy.orm import Session
import logging

from .celery import celery_app
from ..core.database import SessionLocal
from ..models.source import NewsSource
from ..models.article import Article
from ..ai.analyzer import ContentAnalyzer
from ..crawler.tech_crawler import TechCrawler
from ..crawler.social_crawler import SocialCrawler

logger = logging.getLogger(__name__)


@celery_app.task(bind=True)
def crawl_all_sources(self):
    """爬取所有活跃的新闻源"""
    db = SessionLocal()
    try:
        # 获取所有活跃的新闻源
        sources = db.query(NewsSource).filter(
            NewsSource.is_active == True
        ).all()
        
        logger.info(f"开始爬取 {len(sources)} 个新闻源")
        
        total_articles = 0
        successful_sources = 0
        
        for source in sources:
            try:
                # 更新任务状态
                current_task.update_state(
                    state='PROGRESS',
                    meta={
                        'current_source': source.name,
                        'completed': successful_sources,
                        'total': len(sources)
                    }
                )
                
                # 执行爬取任务
                article_count = asyncio.run(crawl_single_source(source))
                total_articles += article_count
                successful_sources += 1
                
                # 更新新闻源的最后爬取时间
                from datetime import datetime
                source.last_crawl_at = datetime.utcnow()
                db.commit()
                
                logger.info(f"成功爬取 {source.name}: {article_count} 篇文章")
                
            except Exception as e:
                logger.error(f"爬取 {source.name} 失败: {e}")
                continue
        
        logger.info(f"爬取完成: {successful_sources}/{len(sources)} 个源，共 {total_articles} 篇文章")
        
        return {
            'total_sources': len(sources),
            'successful_sources': successful_sources,
            'total_articles': total_articles
        }
        
    except Exception as e:
        logger.error(f"爬取任务失败: {e}")
        raise self.retry(countdown=300, max_retries=3)
    finally:
        db.close()


async def crawl_single_source(source: NewsSource) -> int:
    """爬取单个新闻源"""
    try:
        # 根据新闻源类型选择爬虫
        crawler_config = {
            "name": source.name,
            "base_url": source.base_url,
            "selectors": source.selectors or {}
        }
        
        if source.source_type == "social":
            crawler = SocialCrawler(crawler_config)
        else:
            crawler = TechCrawler(crawler_config)
        
        # 执行爬取
        async with crawler:
            await crawler.run(source.id)
        
        # 返回爬取的文章数量（这里简化处理）
        return 10  # 占位符数值
        
    except Exception as e:
        logger.error(f"爬取源 {source.name} 失败: {e}")
        return 0


@celery_app.task(bind=True)
def process_unprocessed_articles(self):
    """处理未经AI分析的文章"""
    db = SessionLocal()
    try:
        # 获取未处理的文章
        articles = db.query(Article).filter(
            Article.is_processed == False,
            Article.is_published == True
        ).limit(50).all()  # 每次处理50篇
        
        if not articles:
            logger.info("没有需要处理的文章")
            return {'processed': 0}
        
        logger.info(f"开始处理 {len(articles)} 篇文章")
        
        analyzer = ContentAnalyzer()
        processed_count = 0
        
        for i, article in enumerate(articles):
            try:
                # 更新任务状态
                current_task.update_state(
                    state='PROGRESS',
                    meta={
                        'current_article': article.title[:50],
                        'completed': i,
                        'total': len(articles)
                    }
                )
                
                # AI分析文章
                analysis_result = asyncio.run(analyzer.analyze_article(article))
                
                # 更新文章信息
                article.ai_score = analysis_result.get("ai_score", 0)
                article.heat_score = analysis_result.get("heat_score", 0)
                article.trend_score = analysis_result.get("trend_score", 0)
                article.ai_summary = analysis_result.get("ai_summary", "")
                article.topic_angles = analysis_result.get("topic_angles", [])
                article.content_outline = analysis_result.get("content_outline", "")
                article.related_keywords = analysis_result.get("related_keywords", [])
                article.is_processed = True
                
                # 更新标签和分类
                if analysis_result.get("tags"):
                    article.tags = analysis_result["tags"]
                
                processed_count += 1
                
                # 批量提交，避免占用数据库太久
                if (i + 1) % 10 == 0:
                    db.commit()
                
            except Exception as e:
                logger.error(f"处理文章失败 {article.id}: {e}")
                continue
        
        db.commit()
        logger.info(f"文章处理完成: {processed_count}/{len(articles)}")
        
        return {'processed': processed_count}
        
    except Exception as e:
        logger.error(f"文章处理任务失败: {e}")
        raise self.retry(countdown=180, max_retries=3)
    finally:
        db.close()


@celery_app.task
def crawl_specific_sources(source_ids: List[int]):
    """爬取指定的新闻源（手动触发）"""
    db = SessionLocal()
    try:
        sources = db.query(NewsSource).filter(
            NewsSource.id.in_(source_ids)
        ).all()
        
        total_articles = 0
        for source in sources:
            try:
                article_count = asyncio.run(crawl_single_source(source))
                total_articles += article_count
                
                # 更新最后爬取时间
                from datetime import datetime
                source.last_crawl_at = datetime.utcnow()
                db.commit()
                
            except Exception as e:
                logger.error(f"手动爬取 {source.name} 失败: {e}")
                continue
        
        return {'total_articles': total_articles}
        
    except Exception as e:
        logger.error(f"手动爬取任务失败: {e}")
        raise
    finally:
        db.close()


@celery_app.task
def analyze_specific_articles(article_ids: List[int]):
    """分析指定的文章（手动触发）"""
    db = SessionLocal()
    try:
        articles = db.query(Article).filter(
            Article.id.in_(article_ids)
        ).all()
        
        analyzer = ContentAnalyzer()
        processed_count = 0
        
        for article in articles:
            try:
                analysis_result = asyncio.run(analyzer.analyze_article(article))
                
                # 更新文章
                article.ai_score = analysis_result.get("ai_score", 0)
                article.heat_score = analysis_result.get("heat_score", 0)
                article.trend_score = analysis_result.get("trend_score", 0)
                article.ai_summary = analysis_result.get("ai_summary", "")
                article.topic_angles = analysis_result.get("topic_angles", [])
                article.content_outline = analysis_result.get("content_outline", "")
                article.related_keywords = analysis_result.get("related_keywords", [])
                article.is_processed = True
                
                if analysis_result.get("tags"):
                    article.tags = analysis_result["tags"]
                
                processed_count += 1
                
            except Exception as e:
                logger.error(f"手动分析文章失败 {article.id}: {e}")
                continue
        
        db.commit()
        return {'processed': processed_count}
        
    except Exception as e:
        logger.error(f"手动分析任务失败: {e}")
        raise
    finally:
        db.close()
