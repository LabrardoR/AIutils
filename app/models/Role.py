""""
models/Role.py
角色（VIP）实体类
"""
from enum import Enum

from tortoise import fields
from tortoise.models import Model

class Role(Model):
    role_id = fields.IntField(pk=True)
    name = fields.CharField(max_length=100, unique=True)
    value = fields.IntField()  # 售价

class RoleEnum(Enum):
    ORDINARY_USER = 0
    VIP_4_0_CHANNEL = 1  # 付费4.0通道
    VIP_PPT_CHANNEL = 2  # 付费PPT通道
    # 可以在这里继续扩展其他角色