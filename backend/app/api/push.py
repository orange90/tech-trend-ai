"""
推送服务API路由
"""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel
from datetime import time

from ..core.database import get_db
from ..models.push import PushConfig
from ..models.user import User
from .auth import get_current_user

router = APIRouter()


class PushConfigUpdate(BaseModel):
    push_time: Optional[str] = None  # "HH:MM" 格式
    push_frequency: Optional[int] = None
    email_enabled: Optional[bool] = None
    sms_enabled: Optional[bool] = None
    content_count: Optional[int] = None
    is_paused: Optional[bool] = None


class PushConfigResponse(BaseModel):
    id: int
    user_id: int
    push_time: str
    push_frequency: int
    email_enabled: bool
    sms_enabled: bool
    content_count: int
    is_active: bool
    is_paused: bool

    class Config:
        from_attributes = True

    @classmethod
    def from_orm(cls, obj):
        return cls(
            id=obj.id,
            user_id=obj.user_id,
            push_time=obj.push_time.strftime("%H:%M"),
            push_frequency=obj.push_frequency,
            email_enabled=obj.email_enabled,
            sms_enabled=obj.sms_enabled,
            content_count=obj.content_count,
            is_active=obj.is_active,
            is_paused=obj.is_paused
        )


@router.get("/config", response_model=PushConfigResponse)
def get_push_config(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取推送配置"""
    config = db.query(PushConfig).filter(
        PushConfig.user_id == current_user.id
    ).first()
    
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="推送配置不存在"
        )
    
    return PushConfigResponse.from_orm(config)


@router.put("/config", response_model=PushConfigResponse)
def update_push_config(
    config_update: PushConfigUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新推送配置"""
    config = db.query(PushConfig).filter(
        PushConfig.user_id == current_user.id
    ).first()
    
    if not config:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="推送配置不存在"
        )
    
    # 更新字段
    update_data = config_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        if field == "push_time" and value:
            # 转换时间格式
            hour, minute = map(int, value.split(":"))
            setattr(config, field, time(hour, minute))
        else:
            setattr(config, field, value)
    
    db.commit()
    db.refresh(config)
    
    return PushConfigResponse.from_orm(config)
