"""
models/user.py
用户实体类
"""
import secrets
import string
import uuid
from datetime import datetime, timedelta

from tortoise.models import Model
from tortoise import fields

def generate_invitation_code(length=6):
    # 使用 secrets 生成一个包含字母和数字的随机字符串
    characters = string.ascii_letters + string.digits  # 可以根据需要增加字符集
    digits = string.digits
    return ''.join(secrets.choice(digits) for i in range(length))

class User(Model):
    user_id = fields.UUIDField(pk=True, default=uuid.uuid4, index=True)
    account = fields.CharField(default="", max_length=100, description="账户")
    username = fields.CharField(default="", max_length=100, description="名称")
    password = fields.CharField(default="", max_length=100, description="密码")
    phone = fields.CharField(default="", max_length=100, description="电话号")
    email = fields.CharField(default="", max_length=100)
    gender = fields.SmallIntField(default=0, description="0 为男，1 为女")
    points = fields.BigIntField(default=0, description="积分")
    photo_url = fields.CharField(default="", max_length=100, description="头像的url(地址)")
    invitation_code = fields.CharField(max_length=30, default=generate_invitation_code, description="邀请码")
    identify = fields.SmallIntField(default=0, description="0-普通用户，1-一级代理商，2-二级代理商，3-管理员")
