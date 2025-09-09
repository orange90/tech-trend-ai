"""
用户相关数据模型
"""
from sqlalchemy import Column, Integer, String, Boolean, DateTime, JSON, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..core.database import Base


class User(Base):
    """用户模型"""
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    phone = Column(String(20), unique=True, index=True)
    hashed_password = Column(String(255), nullable=False)
    
    # 用户信息
    name = Column(String(100))
    is_active = Column(Boolean, default=True)
    is_verified = Column(Boolean, default=False)
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    last_login_at = Column(DateTime(timezone=True))
    
    # 关联关系
    preferences = relationship("UserPreference", back_populates="user", uselist=False)
    push_config = relationship("PushConfig", back_populates="user", uselist=False)
    interactions = relationship("UserArticleInteraction", back_populates="user")
    push_logs = relationship("PushLog", back_populates="user")


class UserPreference(Base):
    """用户偏好设置"""
    __tablename__ = "user_preferences"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    
    # 兴趣标签
    interest_tags = Column(JSON, default=list)  # ["AI", "区块链", "新能源", "生物技术", "硬件"]
    
    # 语言偏好
    language_preference = Column(String(20), default="mixed")  # "chinese", "english", "mixed"
    
    # 内容偏好
    preferred_sources = Column(JSON, default=list)  # 偏好的新闻源ID列表
    excluded_sources = Column(JSON, default=list)   # 排除的新闻源ID列表
    
    # 热度阈值 (0-100)
    heat_threshold = Column(Integer, default=60)
    
    # 时效性权重 (0-100)
    timeliness_weight = Column(Integer, default=70)
    
    # 去重敏感度 (0-100)
    dedup_sensitivity = Column(Integer, default=80)
    
    # 更新时间
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关联关系
    user = relationship("User", back_populates="preferences")
