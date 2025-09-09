"""
文章相关数据模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, JSON, ForeignKey, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..core.database import Base


class Article(Base):
    """文章模型"""
    __tablename__ = "articles"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 基础信息
    title = Column(String(500), nullable=False, index=True)
    url = Column(String(1000), unique=True, nullable=False, index=True)
    content = Column(Text)
    summary = Column(Text)
    
    # 来源信息
    source_id = Column(Integer, ForeignKey("news_sources.id"))
    source_name = Column(String(100))
    author = Column(String(200))
    
    # 分类标签
    category_id = Column(Integer, ForeignKey("article_categories.id"))
    tags = Column(JSON, default=list)  # 技术标签列表
    
    # 统计数据
    view_count = Column(Integer, default=0)
    like_count = Column(Integer, default=0)
    comment_count = Column(Integer, default=0)
    share_count = Column(Integer, default=0)
    
    # AI 分析结果
    ai_score = Column(Float, default=0.0)      # AI评估分数 (0-100)
    heat_score = Column(Float, default=0.0)    # 热度分数 (0-100)
    trend_score = Column(Float, default=0.0)   # 趋势预测分数 (0-100)
    
    # AI生成内容
    ai_summary = Column(Text)                  # AI生成摘要
    topic_angles = Column(JSON, default=list)  # 选题角度建议
    content_outline = Column(Text)             # 内容大纲
    related_keywords = Column(JSON, default=list)  # 相关关键词
    
    # 状态
    is_processed = Column(Boolean, default=False)  # 是否已AI处理
    is_published = Column(Boolean, default=True)   # 是否发布
    
    # 时间
    publish_time = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关联关系
    source = relationship("NewsSource", back_populates="articles")
    category = relationship("ArticleCategory", back_populates="articles")
    interactions = relationship("UserArticleInteraction", back_populates="article")


class ArticleCategory(Base):
    """文章分类"""
    __tablename__ = "article_categories"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), unique=True, nullable=False)
    name_en = Column(String(100), unique=True)
    description = Column(Text)
    
    # 分类权重
    weight = Column(Float, default=1.0)
    
    # 时间
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 关联关系
    articles = relationship("Article", back_populates="category")


class UserArticleInteraction(Base):
    """用户文章交互记录"""
    __tablename__ = "user_article_interactions"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    article_id = Column(Integer, ForeignKey("articles.id"))
    
    # 交互类型
    interaction_type = Column(String(50))  # "view", "like", "share", "click"
    
    # 交互时间
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 关联关系
    user = relationship("User", back_populates="interactions")
    article = relationship("Article", back_populates="interactions")
