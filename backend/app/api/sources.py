"""
新闻源管理API路由
"""
from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from pydantic import BaseModel

from ..core.database import get_db
from ..models.source import NewsSource
from ..models.user import User
from .auth import get_current_user

router = APIRouter()


class NewsSourceResponse(BaseModel):
    id: int
    name: str
    name_en: str
    url: str
    source_type: str
    category: str
    is_active: bool
    is_available: bool
    total_articles: int
    success_rate: float

    class Config:
        from_attributes = True


@router.get("/", response_model=List[NewsSourceResponse])
def get_news_sources(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取所有新闻源"""
    sources = db.query(NewsSource).all()
    return [NewsSourceResponse.from_orm(source) for source in sources]
