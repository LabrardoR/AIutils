# web 服务器
import uvicorn
import os

from starlette.staticfiles import StaticFiles
from tortoise.contrib.fastapi import register_tortoise

from app.api.AI import api_ai
from app.api.admin import api_admin
from app.api.purchase import api_pay
from app.api.upload import api_upload
from app.api.user import api_user
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.api_test import api_test
from app.api.aippt import api_ppt
from app.config.db_config import mysql_config

os.makedirs("static/profile_photo", exist_ok=True)
os.makedirs("static/history", exist_ok=True)
os.makedirs("static/conversation_summary", exist_ok=True)

app = FastAPI()

app.mount("/profile_photo", StaticFiles(directory="./static/profile_photo"), name="用户头像")

app.include_router(api_user, prefix="/user", tags=["用户接口"])

app.include_router(api_admin, prefix="/admin", tags=["管理员接口"])

app.include_router(api_pay, prefix="/pay", tags=["支付相关接口"])

app.include_router(api_ai, prefix="/ai", tags=["AI相关接口"])

app.include_router(api_test, prefix="/test", tags=["测试接口，后期会删除"])

app.include_router(api_upload, prefix="/upload", tags=["上传文件的接口"])

app.include_router(api_ppt, prefix="/aippt", tags=["AI-PPT相关接口"])

app.include_router(api_ppt, prefix="/upload_file", tags=["上传文件"])

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源
    allow_credentials=True,
    allow_methods=["*"],  # 允许所有方法
    allow_headers=["*"],  # 允许所有头
)


# 初始化 Tortoise ORM
register_tortoise(
    app,
    config=mysql_config,
    generate_schemas=False,  # 开发环境可以生成表结构，生产环境建议关闭
    add_exception_handlers=True,  # 显示错误信息
)

@app.get("/")
async def root():
    return {"message": "FastAPI启动成功, 这是一个接口！"}




if __name__ == '__main__':
    uvicorn.run("main:app", host="0.0.0.0", port=8000)
