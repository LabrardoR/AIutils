"""
schemas/admin.py
管理员相关的数据模型
"""
from datetime import datetime


from pydantic import BaseModel, EmailStr, UUID4
from typing import Optional


class MailRequest(BaseModel):
    title: Optional[str]
    content: Optional[str]
    date: Optional[str]


