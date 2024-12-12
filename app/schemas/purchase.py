"""
schemas/purchase.py
购买相关的数据模型
"""
from pydantic import BaseModel, EmailStr, UUID4, field_validator
from typing import Optional

from app.models.Role import RoleEnum


class PurchaseVIPRequest(BaseModel):
    days: int # 周卡、月卡、季卡、年卡
    type: str # 购买的VIP类型

    # 定义一个类方法来验证type字段是否有效
    @field_validator('type')
    def validate_type(cls, v):
        try:
            # 尝试将type字符串匹配到RoleEnum中
            return RoleEnum[v]  # 会根据字符串查找RoleEnum中对应的项
        except KeyError:
            raise ValueError(f"信息错误: {v}")

class PurchasePointsRequest(BaseModel):
    points: int # 购买的积分数量

class UserResponse(BaseModel):
    account: Optional[str] = None
    username: Optional[str] = None
    password: Optional[str] = None
    phone: Optional[str] = None
    points: Optional[int] = None
    gender: Optional[int] = None  # 对应数据库中的 smallint
    email: Optional[str] = None
    is_admin: int