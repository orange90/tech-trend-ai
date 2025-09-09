"""
用户管理API路由
"""
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from pydantic import BaseModel

from ..core.database import get_db
from ..models.user import User, UserPreference
from .auth import get_current_user

router = APIRouter()


# Pydantic 模型
class UserPreferenceUpdate(BaseModel):
    interest_tags: Optional[List[str]] = None
    language_preference: Optional[str] = None
    preferred_sources: Optional[List[int]] = None
    excluded_sources: Optional[List[int]] = None
    heat_threshold: Optional[int] = None
    timeliness_weight: Optional[int] = None
    dedup_sensitivity: Optional[int] = None


class UserPreferenceResponse(BaseModel):
    id: int
    user_id: int
    interest_tags: List[str]
    language_preference: str
    preferred_sources: List[int]
    excluded_sources: List[int]
    heat_threshold: int
    timeliness_weight: int
    dedup_sensitivity: int

    class Config:
        from_attributes = True


@router.get("/preferences", response_model=UserPreferenceResponse)
def get_user_preferences(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """获取用户偏好设置"""
    preference = db.query(UserPreference).filter(
        UserPreference.user_id == current_user.id
    ).first()
    
    if not preference:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户偏好设置不存在"
        )
    
    return UserPreferenceResponse.from_orm(preference)


@router.put("/preferences", response_model=UserPreferenceResponse)
def update_user_preferences(
    preference_update: UserPreferenceUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    """更新用户偏好设置"""
    preference = db.query(UserPreference).filter(
        UserPreference.user_id == current_user.id
    ).first()
    
    if not preference:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户偏好设置不存在"
        )
    
    # 更新字段
    update_data = preference_update.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(preference, field, value)
    
    db.commit()
    db.refresh(preference)
    
    return UserPreferenceResponse.from_orm(preference)
