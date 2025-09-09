"""
仪表板API路由
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func, desc
from pydantic import BaseModel
from typing import List, Dict

from ..core.database import get_db
from ..models.article import Article, ArticleCategory
from ..models.source import NewsSource
from ..models.push import PushLog
from ..models.user import User
from .auth import get_current_user

router = APIRouter()


class DashboardStats(BaseModel):
    total_articles: int
    articles_today: int
    active_sources: int
    total_pushes: int
    categories_stats: List[Dict[str, int]]
    recent_articles: List[str]


@router.get("/stats", response_model=DashboardStats)
def get_dashboard_stats(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取仪表板统计数据"""
    from datetime import datetime, timedelta
    
    # 总文章数
    total_articles = db.query(Article).count()
    
    # 今日文章数
    today = datetime.utcnow().date()
    articles_today = db.query(Article).filter(
        func.date(Article.created_at) == today
    ).count()
    
    # 活跃新闻源数
    active_sources = db.query(NewsSource).filter(
        NewsSource.is_active == True
    ).count()
    
    # 总推送数
    total_pushes = db.query(PushLog).filter(
        PushLog.user_id == current_user.id
    ).count()
    
    # 分类统计
    category_stats = db.query(
        ArticleCategory.name,
        func.count(Article.id)
    ).join(Article.category).group_by(ArticleCategory.name).all()
    
    categories_stats = [
        {"name": name, "count": count} 
        for name, count in category_stats
    ]
    
    # 最近文章标题
    recent_articles = db.query(Article.title).order_by(
        desc(Article.created_at)
    ).limit(5).all()
    
    recent_articles_titles = [title[0] for title in recent_articles]
    
    return DashboardStats(
        total_articles=total_articles,
        articles_today=articles_today,
        active_sources=active_sources,
        total_pushes=total_pushes,
        categories_stats=categories_stats,
        recent_articles=recent_articles_titles
    )
