"""
models/UserRole.py
用户身份关联实体类
"""
from tortoise import fields
from tortoise.models import Model

class UserRole(Model):
    id = fields.BigIntField(pk=True)
    user_id = fields.UUIDField(default="", index=True)
    role_id = fields.IntField(default=0, index=True)
    expire_time = fields.DatetimeField(description="会员过期时间")
