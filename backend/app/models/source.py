"""
新闻源相关数据模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, JSON, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..core.database import Base


class NewsSource(Base):
    """新闻源配置"""
    __tablename__ = "news_sources"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 基础信息
    name = Column(String(200), nullable=False, unique=True)
    name_en = Column(String(200))
    url = Column(String(500), nullable=False)
    base_url = Column(String(200), nullable=False)
    
    # 分类
    source_type = Column(String(50))  # "domestic", "foreign", "social"
    category = Column(String(100))    # "tech_news", "social_media", "forum"
    
    # 爬虫配置
    crawler_config = Column(JSON, default=dict)  # 爬虫配置信息
    selectors = Column(JSON, default=dict)       # CSS选择器配置
    
    # 爬取设置
    crawl_interval = Column(Integer, default=3600)  # 爬取间隔(秒)
    max_pages = Column(Integer, default=5)           # 最大页数
    
    # 状态
    is_active = Column(Boolean, default=True)
    is_available = Column(Boolean, default=True)  # 网站是否可访问
    
    # 统计信息
    total_articles = Column(Integer, default=0)
    success_rate = Column(Float, default=0.0)     # 爬取成功率
    avg_quality = Column(Float, default=0.0)      # 平均内容质量
    
    # 权重设置
    source_weight = Column(Float, default=1.0)    # 源权重
    quality_weight = Column(Float, default=1.0)   # 质量权重
    
    # 时间
    last_crawl_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关联关系
    articles = relationship("Article", back_populates="source")
