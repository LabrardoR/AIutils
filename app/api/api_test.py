"""
api_test.py
测试用的接口，生产环境会删除
"""
from typing import Optional
from venv import create

from anyio import current_time
from fastapi import APIRouter, File, UploadFile, Depends, HTTPException
import secrets
import string
import os

from pydantic import BaseModel

from app.models.CAKEY import CAKEY
from app.models.CAKEY_VIP import CAKEY_VIP
from app.models.User import User
from app.utils.user import get_current_user
from pathlib import Path
# 配置目录路径

api_test = APIRouter()

from fastapi import FastAPI, UploadFile, File, HTTPException
import os


class AddCakeyRequest(BaseModel):
    number: int # 数量
    value: int # 价值

class AddCakeyVIPRequest(BaseModel):
    number: int  # 数量
    type: int # VIP的类型
    days: int # VIP的有效时长

@api_test.post("/add_cakey", description="添加卡密（积分型）")

async def add_cakey(add_cakey_request: AddCakeyRequest):
    i = 0
    while i < add_cakey_request.number:
        await CAKEY.create(
            password = generate_secure_password(),
            value = add_cakey_request.value
        )
        i += 1
    return

@api_test.post("/add_cakey_vip" ,description="添加卡密（VIP型")
async def add_cakey_vip(add_cakey_vip_request: AddCakeyVIPRequest):
    i = 0
    while i < add_cakey_vip_request.number:
        await CAKEY_VIP.create(
            password=generate_secure_password(),
            type=add_cakey_vip_request.type,
            days=add_cakey_vip_request.days
        )
        i += 1
    return


# 生成一个强密钥
def generate_secure_password(length: int = 50) -> str:
    # 字母、数字、特殊符号集合
    alphabet = string.ascii_letters + string.digits
    # 使用 secrets 模块生成高强度的随机密码
    return ''.join(secrets.choice(alphabet) for _ in range(length))
