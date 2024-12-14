"""
api_test.py
测试用的接口，生产环境会删除
"""

from fastapi import APIRouter, File, UploadFile, Depends, HTTPException
import secrets
import string
import os

from app.models.CAKEY import CAKEY
from app.models.User import User
from app.utils.user import get_current_user
from pathlib import Path
# 配置目录路径

api_test = APIRouter()

from fastapi import FastAPI, UploadFile, File, HTTPException
import os


api_test.post("/add_cakey", description="添加卡密")
async def add_cakey():
    await CAKEY.create(
        password = generate_secure_password(),
        value = 1000,


    )
    return
# 生成一个强密钥
def generate_secure_password(length: int = 50) -> str:
    # 字母、数字、特殊符号集合
    alphabet = string.ascii_letters + string.digits + string.punctuation
    # 使用 secrets 模块生成高强度的随机密码
    return ''.join(secrets.choice(alphabet) for _ in range(length))
