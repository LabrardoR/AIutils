"""
api_test.py
测试用的接口，生产环境会删除
"""

from fastapi import APIRouter, File, UploadFile, Depends, HTTPException
import os

from app.models.User import User
from app.utils.user import get_current_user
from pathlib import Path
# 配置目录路径

api_test = APIRouter()

from fastapi import FastAPI, UploadFile, File, HTTPException
import os


