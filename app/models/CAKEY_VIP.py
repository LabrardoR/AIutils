"""
CAKEY_VIP.py
卡密 -> VIP型
"""

from tortoise import fields
from tortoise.models import Model


class CAKEY_VIP(Model):
    id = fields.BigIntField(pk=True)
    password = fields.CharField(max_length=255, description="密钥")
    is_used = fields.SmallIntField(default=0, description="默认为0-未使用，1-已使用")
    type = fields.IntField(default=0, description="哪一类型的VIP")
    days = fields.IntField(default=0, description="VIP有效时长，单位：天")
    created_time = fields.DatetimeField(auto_now_add=True, description="卡密创建时间")  # 创建时间
    used_time = fields.DatetimeField(auto_now_add=True, description="卡密使用时间")
