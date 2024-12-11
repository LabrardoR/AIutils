from tortoise import fields
from tortoise.models import Model

class UserRole(Model):
    user = fields.ForeignKeyField("models.User", related_name="user_roles")
    role = fields.ForeignKeyField("models.Role", related_name="role_users")
    expire_time = fields.DatetimeField(description="会员过期时间")

    class Meta:
        unique_together = ('user', 'role')