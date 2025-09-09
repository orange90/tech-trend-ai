"""
Celery 应用配置
"""
from celery import Celery
from celery.schedules import crontab
from ..core.config import settings

# 创建Celery应用
celery_app = Celery(
    "techtrend_ai",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=[
        "app.tasks.crawler_tasks",
        "app.tasks.push_tasks", 
        "app.tasks.cleanup_tasks"
    ]
)

# Celery配置
celery_app.conf.update(
    # 时区设置
    timezone='Asia/Shanghai',
    enable_utc=True,
    
    # 任务序列化
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    
    # 任务结果过期时间
    result_expires=3600,
    
    # 任务路由
    task_routes={
        'app.tasks.crawler_tasks.*': {'queue': 'crawler'},
        'app.tasks.push_tasks.*': {'queue': 'push'},
        'app.tasks.cleanup_tasks.*': {'queue': 'cleanup'},
    },
    
    # 工作进程设置
    worker_prefetch_multiplier=1,
    task_acks_late=True,
    
    # 定时任务配置
    beat_schedule={
        # 每小时执行一次爬虫任务
        'crawl-sources-hourly': {
            'task': 'app.tasks.crawler_tasks.crawl_all_sources',
            'schedule': crontab(minute=0),  # 每小时的0分执行
        },
        
        # 每30分钟处理一次未分析的文章
        'process-articles': {
            'task': 'app.tasks.crawler_tasks.process_unprocessed_articles',
            'schedule': crontab(minute='*/30'),
        },
        
        # 每日推送任务（早上8点）
        'daily-push': {
            'task': 'app.tasks.push_tasks.send_daily_push',
            'schedule': crontab(hour=8, minute=0),
        },
        
        # 每日清理任务（凌晨2点）
        'daily-cleanup': {
            'task': 'app.tasks.cleanup_tasks.cleanup_old_articles',
            'schedule': crontab(hour=2, minute=0),
        },
        
        # 每日更新新闻源统计（凌晨3点）
        'update-source-stats': {
            'task': 'app.tasks.cleanup_tasks.update_source_stats',
            'schedule': crontab(hour=3, minute=0),
        },
    },
)

# 任务重试配置
celery_app.conf.task_default_retry_delay = 60  # 重试延迟60秒
celery_app.conf.task_max_retries = 3  # 最大重试3次
