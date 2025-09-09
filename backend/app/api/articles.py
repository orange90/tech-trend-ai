"""
文章管理API路由
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session
from sqlalchemy import desc
from pydantic import BaseModel
from datetime import datetime

from ..core.database import get_db
from ..models.article import Article
from ..models.user import User
from .auth import get_current_user

router = APIRouter()


# Pydantic 模型
class ArticleResponse(BaseModel):
    id: int
    title: str
    url: str
    summary: Optional[str]
    source_name: Optional[str]
    author: Optional[str]
    tags: List[str]
    ai_score: float
    heat_score: float
    trend_score: float
    ai_summary: Optional[str]
    topic_angles: List[str]
    publish_time: Optional[datetime]
    created_at: datetime

    class Config:
        from_attributes = True


class ArticleListResponse(BaseModel):
    articles: List[ArticleResponse]
    total: int
    page: int
    page_size: int
    has_next: bool


@router.get("/", response_model=ArticleListResponse)
def get_articles(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    category: Optional[str] = Query(None),
    tags: Optional[str] = Query(None),
    min_score: Optional[float] = Query(None, ge=0, le=100),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取文章列表"""
    query = db.query(Article).filter(Article.is_published == True)
    
    # 分类筛选
    if category:
        query = query.join(Article.category).filter(
            Article.category.has(name=category)
        )
    
    # 标签筛选
    if tags:
        tag_list = [tag.strip() for tag in tags.split(",")]
        query = query.filter(Article.tags.op("&&")(tag_list))
    
    # 分数筛选
    if min_score:
        query = query.filter(Article.ai_score >= min_score)
    
    # 分页
    total = query.count()
    articles = query.order_by(desc(Article.created_at)).offset(
        (page - 1) * page_size
    ).limit(page_size).all()
    
    return ArticleListResponse(
        articles=[ArticleResponse.from_orm(article) for article in articles],
        total=total,
        page=page,
        page_size=page_size,
        has_next=total > page * page_size
    )


@router.get("/{article_id}", response_model=ArticleResponse)
def get_article(
    article_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取单个文章详情"""
    article = db.query(Article).filter(Article.id == article_id).first()
    
    if not article:
        raise HTTPException(
            status_code=404,
            detail="文章不存在"
        )
    
    return ArticleResponse.from_orm(article)


@router.get("/recommendations/", response_model=List[ArticleResponse])
def get_recommendations(
    limit: int = Query(10, ge=1, le=50),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取推荐文章"""
    # 简单的推荐逻辑：根据AI分数和热度分数排序
    articles = db.query(Article).filter(
        Article.is_published == True
    ).order_by(
        desc((Article.ai_score + Article.heat_score) / 2)
    ).limit(limit).all()
    
    return [ArticleResponse.from_orm(article) for article in articles]
