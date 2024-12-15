"""
CAKEY.py
卡密 -> 积分型
"""
import secrets
import string
from tortoise import fields
from tortoise.models import Model

# 生成一个强密钥
def generate_secure_password(length: int = 50) -> str:
    # 字母、数字、特殊符号集合
    alphabet = string.ascii_letters + string.digits + string.punctuation
    # 使用 secrets 模块生成高强度的随机密码
    return ''.join(secrets.choice(alphabet) for _ in range(length))

class CAKEY(Model):
    id = fields.BigIntField(pk=True)
    password = fields.CharField(max_length=255, description="密钥")
    is_used = fields.SmallIntField(default=0, description="默认为0-未使用，1-已使用")
    value = fields.IntField(description="面额")
    created_time = fields.DatetimeField(auto_now_add=True, description="卡密创建时间")  # 创建时间
    used_time = fields.DatetimeField(auto_now_add=True, description="卡密使用时间")
