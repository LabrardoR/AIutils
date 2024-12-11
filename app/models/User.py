# user.py
import uuid
from datetime import datetime, timedelta

from tortoise.models import Model
from tortoise import fields

class User(Model):
    id = fields.UUIDField(pk=True, default=uuid.uuid4, index=True)
    account = fields.CharField(default="", max_length=100, description="账户")
    username = fields.CharField(default="", max_length=100, description="名称")
    password = fields.CharField(default="", max_length=100, description="密码")
    phone = fields.CharField(default="", max_length=100, description="电话号")
    email = fields.CharField(default="", max_length=100)
    gender = fields.SmallIntField(default=0, description="0 为男，1 为女")
    points = fields.BigIntField(default=0, description="积分")
    roles = fields.ManyToManyField("models.Role", through="models.UserRole", related_name="users")
    is_admin = fields.SmallIntField(default=0, description="0-不是管理员，1-是管理员")
