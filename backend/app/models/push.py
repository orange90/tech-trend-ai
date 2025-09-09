"""
推送相关数据模型
"""
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, JSON, ForeignKey, Time
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from ..core.database import Base


class PushConfig(Base):
    """推送配置"""
    __tablename__ = "push_configs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), unique=True)
    
    # 推送时间设置
    push_time = Column(Time, nullable=False)  # 推送时间
    push_frequency = Column(Integer, default=1)  # 每日推送次数 (1-3)
    
    # 推送方式
    email_enabled = Column(Boolean, default=True)
    sms_enabled = Column(Boolean, default=False)
    
    # 内容设置
    content_count = Column(Integer, default=10)  # 每次推送内容数量 (5-20)
    
    # 推送状态
    is_active = Column(Boolean, default=True)
    is_paused = Column(Boolean, default=False)  # 临时暂停
    
    # 暂停时间设置
    pause_until = Column(DateTime(timezone=True))  # 暂停到什么时候
    
    # 时间
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关联关系
    user = relationship("User", back_populates="push_config")
    push_logs = relationship("PushLog", back_populates="config")


class PushLog(Base):
    """推送记录"""
    __tablename__ = "push_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    config_id = Column(Integer, ForeignKey("push_configs.id"))
    
    # 推送信息
    push_type = Column(String(20))  # "email", "sms"
    push_content = Column(Text)     # 推送内容
    article_ids = Column(JSON, default=list)  # 推送的文章ID列表
    
    # 推送状态
    status = Column(String(20), default="pending")  # "pending", "sent", "failed"
    error_message = Column(Text)  # 错误信息
    
    # 用户反馈
    is_opened = Column(Boolean, default=False)  # 是否打开
    is_clicked = Column(Boolean, default=False)  # 是否点击
    click_count = Column(Integer, default=0)    # 点击次数
    
    # 时间
    sent_at = Column(DateTime(timezone=True))
    opened_at = Column(DateTime(timezone=True))
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    
    # 关联关系
    user = relationship("User", back_populates="push_logs")
    config = relationship("PushConfig", back_populates="push_logs")
