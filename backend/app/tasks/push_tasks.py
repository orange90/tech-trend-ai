"""
推送相关后台任务
"""
from typing import List, Dict, Any
from datetime import datetime, timedelta, time
from celery import current_task
from sqlalchemy.orm import Session
import logging

from .celery import celery_app
from ..core.database import SessionLocal
from ..models.user import User
from ..models.push import PushConfig, PushLog
from ..models.article import Article
from ..ai.recommender import ContentRecommender
from ..ai.topic_generator import TopicGenerator
from ..services.email_service import EmailService
from ..services.sms_service import SMSService

logger = logging.getLogger(__name__)


@celery_app.task(bind=True)
def send_daily_push(self):
    """发送每日推送"""
    db = SessionLocal()
    try:
        # 获取所有需要推送的用户配置
        current_time = datetime.utcnow().time()
        
        # 获取当前小时需要推送的用户（考虑时区差异，这里简化处理）
        push_configs = db.query(PushConfig).join(User).filter(
            PushConfig.is_active == True,
            PushConfig.is_paused == False,
            User.is_active == True
        ).all()
        
        # 筛选出当前时间需要推送的用户
        configs_to_push = []
        for config in push_configs:
            # 简化的时间匹配（实际应用中需要考虑时区）
            if abs((config.push_time.hour - current_time.hour) % 24) <= 1:
                configs_to_push.append(config)
        
        logger.info(f"开始为 {len(configs_to_push)} 个用户发送每日推送")
        
        successful_pushes = 0
        total_configs = len(configs_to_push)
        
        for i, config in enumerate(configs_to_push):
            try:
                # 更新任务状态
                current_task.update_state(
                    state='PROGRESS',
                    meta={
                        'current_user': config.user.email,
                        'completed': i,
                        'total': total_configs
                    }
                )
                
                # 发送推送给单个用户
                result = send_user_push.delay(config.user_id)
                
                if result:
                    successful_pushes += 1
                
            except Exception as e:
                logger.error(f"为用户 {config.user_id} 发送推送失败: {e}")
                continue
        
        logger.info(f"每日推送完成: {successful_pushes}/{total_configs}")
        
        return {
            'total_users': total_configs,
            'successful_pushes': successful_pushes
        }
        
    except Exception as e:
        logger.error(f"每日推送任务失败: {e}")
        raise self.retry(countdown=300, max_retries=2)
    finally:
        db.close()


@celery_app.task(bind=True)
def send_user_push(self, user_id: int):
    """为单个用户发送推送"""
    db = SessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        if not user or not user.push_config:
            return {'status': 'user_not_found'}
        
        config = user.push_config
        
        # 检查今日是否已推送（避免重复推送）
        today = datetime.utcnow().date()
        today_pushes = db.query(PushLog).filter(
            PushLog.user_id == user_id,
            PushLog.created_at >= datetime.combine(today, time.min),
            PushLog.status == 'sent'
        ).count()
        
        if today_pushes >= config.push_frequency:
            logger.info(f"用户 {user_id} 今日推送次数已达上限")
            return {'status': 'quota_exceeded'}
        
        # 获取推荐内容
        recommender = ContentRecommender()
        recommended_articles = recommender.recommend_articles(
            user_id, 
            limit=config.content_count
        )
        
        if not recommended_articles:
            logger.warning(f"用户 {user_id} 没有可推荐的内容")
            return {'status': 'no_content'}
        
        # 生成选题
        topic_generator = TopicGenerator()
        user_interests = user.preferences.interest_tags if user.preferences else []
        topics = []
        
        try:
            # 简化版本：只为推荐文章生成选题
            topics = asyncio.run(topic_generator.generate_topics(
                recommended_articles[:5], 
                user_interests
            ))
        except Exception as e:
            logger.error(f"为用户 {user_id} 生成选题失败: {e}")
        
        # 准备推送内容
        push_content = prepare_push_content(recommended_articles, topics, user.preferences)
        
        # 记录推送日志
        push_log = PushLog(
            user_id=user_id,
            config_id=config.id,
            push_type='email' if config.email_enabled else 'sms',
            push_content=push_content['text_content'],
            article_ids=[article['id'] for article in recommended_articles],
            status='pending'
        )
        db.add(push_log)
        db.commit()
        
        # 发送邮件
        if config.email_enabled:
            try:
                email_service = EmailService()
                email_sent = email_service.send_daily_digest(
                    user.email,
                    user.name or "用户",
                    push_content
                )
                
                if email_sent:
                    push_log.status = 'sent'
                    push_log.sent_at = datetime.utcnow()
                    logger.info(f"成功为用户 {user_id} 发送邮件推送")
                else:
                    push_log.status = 'failed'
                    push_log.error_message = "邮件发送失败"
                
            except Exception as e:
                push_log.status = 'failed'
                push_log.error_message = str(e)
                logger.error(f"为用户 {user_id} 发送邮件失败: {e}")
        
        # 发送短信
        if config.sms_enabled and user.phone:
            try:
                sms_service = SMSService()
                sms_sent = sms_service.send_daily_digest(
                    user.phone,
                    push_content['sms_content']
                )
                
                if sms_sent:
                    # 如果邮件和短信都发送，以最后一个为准
                    push_log.status = 'sent'
                    push_log.sent_at = datetime.utcnow()
                    logger.info(f"成功为用户 {user_id} 发送短信推送")
                else:
                    if push_log.status != 'sent':  # 如果邮件已经成功，不覆盖状态
                        push_log.status = 'failed'
                        push_log.error_message = "短信发送失败"
                
            except Exception as e:
                if push_log.status != 'sent':
                    push_log.status = 'failed'
                    push_log.error_message = str(e)
                logger.error(f"为用户 {user_id} 发送短信失败: {e}")
        
        db.commit()
        
        return {
            'status': 'completed',
            'push_status': push_log.status,
            'article_count': len(recommended_articles),
            'topic_count': len(topics)
        }
        
    except Exception as e:
        logger.error(f"为用户 {user_id} 推送失败: {e}")
        raise self.retry(countdown=120, max_retries=2)
    finally:
        db.close()


def prepare_push_content(articles: List[Dict[str, Any]], 
                        topics: List[Dict[str, Any]], 
                        preferences) -> Dict[str, Any]:
    """准备推送内容"""
    
    # 邮件内容
    email_content = {
        'subject': f'TechTrend AI 每日科技热点 - {datetime.now().strftime("%Y年%m月%d日")}',
        'articles': articles,
        'topics': topics[:5],  # 限制选题数量
        'user_interests': preferences.interest_tags if preferences else []
    }
    
    # 短信内容（简化版）
    top_articles = articles[:3]
    sms_content = f"【TechTrend AI】今日热点: "
    for i, article in enumerate(top_articles, 1):
        sms_content += f"{i}.{article['title'][:20]}... "
    
    sms_content += f"共{len(articles)}条内容等您查看。"
    
    # 纯文本内容
    text_content = f"今日科技热点推送 ({len(articles)}条)\n\n"
    for i, article in enumerate(articles, 1):
        text_content += f"{i}. {article['title']}\n"
        text_content += f"   来源: {article['source_name']}\n"
        text_content += f"   评分: {article['ai_score']:.1f}\n"
        if article.get('reasons'):
            text_content += f"   推荐理由: {', '.join(article['reasons'][:2])}\n"
        text_content += f"   链接: {article['url']}\n\n"
    
    if topics:
        text_content += "\n选题建议:\n"
        for i, topic in enumerate(topics[:3], 1):
            text_content += f"{i}. {topic['title']}\n"
            text_content += f"   角度: {topic['angle']}\n\n"
    
    return {
        'email_content': email_content,
        'sms_content': sms_content,
        'text_content': text_content
    }


@celery_app.task
def send_test_push(user_id: int):
    """发送测试推送（手动触发）"""
    return send_user_push(user_id)


@celery_app.task
def send_emergency_push(user_ids: List[int], content: str):
    """发送紧急推送（重要科技新闻）"""
    db = SessionLocal()
    try:
        users = db.query(User).filter(User.id.in_(user_ids)).all()
        
        successful_sends = 0
        
        for user in users:
            try:
                if user.push_config and user.push_config.email_enabled:
                    email_service = EmailService()
                    sent = email_service.send_emergency_alert(
                        user.email,
                        user.name or "用户",
                        content
                    )
                    
                    if sent:
                        successful_sends += 1
                        
                        # 记录推送日志
                        push_log = PushLog(
                            user_id=user.id,
                            config_id=user.push_config.id,
                            push_type='email',
                            push_content=content,
                            status='sent',
                            sent_at=datetime.utcnow()
                        )
                        db.add(push_log)
                
            except Exception as e:
                logger.error(f"为用户 {user.id} 发送紧急推送失败: {e}")
                continue
        
        db.commit()
        
        return {
            'total_users': len(users),
            'successful_sends': successful_sends
        }
        
    except Exception as e:
        logger.error(f"紧急推送任务失败: {e}")
        raise
    finally:
        db.close()


# 导入asyncio用于异步调用
import asyncio
