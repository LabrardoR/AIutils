# role.py
from tortoise import fields
from tortoise.models import Model

class Role(Model):
    id = fields.IntField(pk=True)
    name = fields.CharField(max_length=100, unique=True)
    value = fields.IntField()  # 枚举值

    class Meta:
        unique_together = ('name', 'value')
