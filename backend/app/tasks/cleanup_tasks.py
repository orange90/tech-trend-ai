"""
清理和维护相关后台任务
"""
from datetime import datetime, timedelta
from sqlalchemy.orm import Session
from sqlalchemy import func, and_
import logging

from .celery import celery_app
from ..core.database import SessionLocal
from ..models.article import Article, UserArticleInteraction
from ..models.push import PushLog
from ..models.source import NewsSource

logger = logging.getLogger(__name__)


@celery_app.task
def cleanup_old_articles():
    """清理过期文章"""
    db = SessionLocal()
    try:
        # 删除30天前的文章（保留重要文章）
        cutoff_date = datetime.utcnow() - timedelta(days=30)
        
        # 删除条件：创建时间超过30天且AI评分低于60分
        old_articles = db.query(Article).filter(
            and_(
                Article.created_at < cutoff_date,
                Article.ai_score < 60
            )
        )
        
        count_before = old_articles.count()
        
        # 删除关联的用户交互记录
        article_ids = [article.id for article in old_articles.all()]
        if article_ids:
            db.query(UserArticleInteraction).filter(
                UserArticleInteraction.article_id.in_(article_ids)
            ).delete(synchronize_session=False)
        
        # 删除文章
        old_articles.delete(synchronize_session=False)
        
        # 清理更老的推送日志（60天前）
        very_old_date = datetime.utcnow() - timedelta(days=60)
        old_push_logs = db.query(PushLog).filter(
            PushLog.created_at < very_old_date
        )
        
        push_logs_count = old_push_logs.count()
        old_push_logs.delete(synchronize_session=False)
        
        db.commit()
        
        logger.info(f"清理完成: 删除了 {count_before} 篇文章和 {push_logs_count} 条推送日志")
        
        return {
            'deleted_articles': count_before,
            'deleted_push_logs': push_logs_count
        }
        
    except Exception as e:
        logger.error(f"清理任务失败: {e}")
        db.rollback()
        raise
    finally:
        db.close()


@celery_app.task
def update_source_stats():
    """更新新闻源统计信息"""
    db = SessionLocal()
    try:
        sources = db.query(NewsSource).all()
        updated_count = 0
        
        for source in sources:
            try:
                # 计算总文章数
                total_articles = db.query(Article).filter(
                    Article.source_id == source.id
                ).count()
                
                # 计算最近7天的文章数
                week_ago = datetime.utcnow() - timedelta(days=7)
                recent_articles = db.query(Article).filter(
                    and_(
                        Article.source_id == source.id,
                        Article.created_at >= week_ago
                    )
                ).count()
                
                # 计算平均质量分（AI评分）
                avg_quality = db.query(func.avg(Article.ai_score)).filter(
                    and_(
                        Article.source_id == source.id,
                        Article.ai_score > 0
                    )
                ).scalar() or 0
                
                # 计算成功率（这里简化为有内容的文章比例）
                total_with_content = db.query(Article).filter(
                    and_(
                        Article.source_id == source.id,
                        Article.content.isnot(None),
                        Article.content != ""
                    )
                ).count()
                
                success_rate = (total_with_content / max(total_articles, 1)) * 100
                
                # 更新统计信息
                source.total_articles = total_articles
                source.avg_quality = float(avg_quality)
                source.success_rate = success_rate
                
                # 根据最近表现调整源权重
                if recent_articles > 0 and avg_quality > 70:
                    source.source_weight = min(source.source_weight * 1.1, 2.0)
                elif recent_articles == 0 or avg_quality < 40:
                    source.source_weight = max(source.source_weight * 0.9, 0.1)
                
                # 检查源是否可用（这里简化处理）
                if recent_articles == 0 and source.last_crawl_at:
                    days_since_last_crawl = (datetime.utcnow() - source.last_crawl_at).days
                    if days_since_last_crawl > 7:
                        source.is_available = False
                    
                updated_count += 1
                
            except Exception as e:
                logger.error(f"更新源统计失败 {source.name}: {e}")
                continue
        
        db.commit()
        
        logger.info(f"更新了 {updated_count} 个新闻源的统计信息")
        
        return {'updated_sources': updated_count}
        
    except Exception as e:
        logger.error(f"更新源统计任务失败: {e}")
        db.rollback()
        raise
    finally:
        db.close()


@celery_app.task
def cleanup_duplicate_articles():
    """清理重复文章"""
    db = SessionLocal()
    try:
        # 查找标题相似的文章
        duplicates_removed = 0
        
        # 获取所有文章，按标题分组
        articles = db.query(Article).order_by(Article.created_at.desc()).all()
        
        seen_titles = {}
        articles_to_remove = []
        
        for article in articles:
            # 简化标题进行比较
            clean_title = article.title.lower().strip()
            clean_title = clean_title.replace(" ", "").replace("-", "").replace("_", "")
            
            if clean_title in seen_titles:
                # 保留AI评分更高的文章
                existing_article = seen_titles[clean_title]
                if article.ai_score > existing_article.ai_score:
                    articles_to_remove.append(existing_article)
                    seen_titles[clean_title] = article
                else:
                    articles_to_remove.append(article)
            else:
                seen_titles[clean_title] = article
        
        # 删除重复文章
        for article in articles_to_remove:
            # 删除关联的交互记录
            db.query(UserArticleInteraction).filter(
                UserArticleInteraction.article_id == article.id
            ).delete(synchronize_session=False)
            
            # 删除文章
            db.delete(article)
            duplicates_removed += 1
        
        db.commit()
        
        logger.info(f"清理了 {duplicates_removed} 篇重复文章")
        
        return {'removed_duplicates': duplicates_removed}
        
    except Exception as e:
        logger.error(f"清理重复文章任务失败: {e}")
        db.rollback()
        raise
    finally:
        db.close()


@celery_app.task
def optimize_database():
    """优化数据库性能"""
    db = SessionLocal()
    try:
        # PostgreSQL 的维护操作
        operations_performed = []
        
        # 更新表统计信息
        try:
            db.execute("ANALYZE;")
            operations_performed.append("analyze")
        except Exception as e:
            logger.warning(f"ANALYZE 操作失败: {e}")
        
        # 清理无用数据
        try:
            db.execute("VACUUM;")
            operations_performed.append("vacuum")
        except Exception as e:
            logger.warning(f"VACUUM 操作失败: {e}")
        
        db.commit()
        
        logger.info(f"数据库优化完成: {', '.join(operations_performed)}")
        
        return {'operations': operations_performed}
        
    except Exception as e:
        logger.error(f"数据库优化任务失败: {e}")
        raise
    finally:
        db.close()


@celery_app.task
def generate_daily_report():
    """生成每日运营报告"""
    db = SessionLocal()
    try:
        today = datetime.utcnow().date()
        yesterday = today - timedelta(days=1)
        
        # 统计昨日数据
        yesterday_start = datetime.combine(yesterday, datetime.min.time())
        yesterday_end = datetime.combine(yesterday, datetime.max.time())
        
        # 文章统计
        new_articles = db.query(Article).filter(
            and_(
                Article.created_at >= yesterday_start,
                Article.created_at <= yesterday_end
            )
        ).count()
        
        # 推送统计
        total_pushes = db.query(PushLog).filter(
            and_(
                PushLog.created_at >= yesterday_start,
                PushLog.created_at <= yesterday_end
            )
        ).count()
        
        successful_pushes = db.query(PushLog).filter(
            and_(
                PushLog.created_at >= yesterday_start,
                PushLog.created_at <= yesterday_end,
                PushLog.status == 'sent'
            )
        ).count()
        
        # 用户活跃度
        active_users = db.query(UserArticleInteraction).filter(
            and_(
                UserArticleInteraction.created_at >= yesterday_start,
                UserArticleInteraction.created_at <= yesterday_end
            )
        ).distinct(UserArticleInteraction.user_id).count()
        
        # 热门文章（昨日AI评分最高的前10篇）
        top_articles = db.query(Article).filter(
            and_(
                Article.created_at >= yesterday_start,
                Article.created_at <= yesterday_end
            )
        ).order_by(Article.ai_score.desc()).limit(10).all()
        
        report = {
            'date': yesterday.isoformat(),
            'new_articles': new_articles,
            'total_pushes': total_pushes,
            'successful_pushes': successful_pushes,
            'push_success_rate': (successful_pushes / max(total_pushes, 1)) * 100,
            'active_users': active_users,
            'top_articles': [
                {
                    'title': article.title,
                    'ai_score': article.ai_score,
                    'source_name': article.source_name
                } for article in top_articles
            ]
        }
        
        logger.info(f"每日报告生成完成: {yesterday}")
        
        return report
        
    except Exception as e:
        logger.error(f"生成每日报告失败: {e}")
        raise
    finally:
        db.close()
