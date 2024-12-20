"""
api_test.py
测试用的接口，生产环境会删除
"""
import json
from datetime import datetime
from typing import Optional

from anyio import current_time
from fastapi import APIRouter, File, UploadFile, Depends, HTTPException
import secrets
import string
import os
from fastapi import APIRouter, HTTPException, Depends, Request
from pydantic import BaseModel

from app.api.AI import is_file_exist
from app.config.constant import REDIS_AI_CHAT_NEW_DIALOGUE, REDIS_AI_CHAT_DIALOGUE_NAME
from app.models.CAKEY import CAKEY
from app.models.CAKEY_VIP import CAKEY_VIP
from app.models.User import User
from app.schemas.AI import NewDialogueRequest
from app.utils.redis import get_redis
from app.utils.user import get_current_user
from pathlib import Path
# 配置目录路径

api_test = APIRouter()

redis_client = get_redis()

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


@api_test.post("/new_dialogue", description="是否创建新会话，select==0不创建，==1创建，如果使用旧会话，需要传入旧会话名称")
async def get_memory(new_dialogue_request: NewDialogueRequest, request: Request,
                     current_user: User = Depends(get_current_user)):
    select = new_dialogue_request.select
    file_name = new_dialogue_request.file_name

    result = redis_client.set(REDIS_AI_CHAT_NEW_DIALOGUE + str(current_user.user_id), 0)

    # 创建新文件并返回
    if select == 1:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        history_dir = Path(__file__).resolve().parent.parent.parent / 'history'
        print(f"历史文件目录路径: {history_dir}")

        if not os.path.exists(history_dir):
            os.makedirs(history_dir)
        # 数据内容
        data = [
            {
                "role": "assistant",
                "content": "有什么可以帮忙的？"
            }
        ]

        file_name = f"{current_user.phone}_{timestamp}.json"
        history_file = os.path.join(history_dir, file_name)
        with open(history_file, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

        # 更新Redis中的对话名称
        result = redis_client.set(REDIS_AI_CHAT_DIALOGUE_NAME + str(current_user.user_id), file_name)
        print(f"已更新Redis中的对话名称: {file_name}")
        return {"message": "创建新会话成功！", "file_name": file_name}
    else:
        return {"message" : "不创建"}

# 生成一个强密钥
def generate_secure_password(length: int = 50) -> str:
    # 字母、数字、特殊符号集合
    alphabet = string.ascii_letters + string.digits
    # 使用 secrets 模块生成高强度的随机密码
    return ''.join(secrets.choice(alphabet) for _ in range(length))
