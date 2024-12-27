"""
admin.py
存放用户相关接口，如登录注册修改信息等
"""
import json
import os
from datetime import datetime

from fastapi import APIRouter, HTTPException

from app.config.constant import ADMIN_ROLE
from app.schemas.GeneralResponse import ResponseModel
from app.schemas.admin import MailRequest
from app.utils.user import get_current_user

api_admin = APIRouter()



@api_admin.post("/send_message", description="发送站内信(时间传入格式为2024-12-27,不传入的话则默认为当前时间)")
async def send_message(token : str, mail_request : MailRequest):
    current_user = get_current_user(token)
    if current_user.identify != ADMIN_ROLE:
        return ResponseModel.fail("无管理员权限！")

    # 站内信文件路径
    MAIL_DIR = './static/mail.json'

    # 构建新的站内信数据
    new_message = {
        "title": mail_request.title or "无标题",
        "content": mail_request.content or "无内容",
        "date": mail_request.date or str(datetime.now().strftime("%Y-%m-%d")),
    }

    # 如果文件存在，读取文件并追加新的站内信数据
    if os.path.exists(MAIL_DIR):
        with open(MAIL_DIR, 'r', encoding='utf-8') as file:
            try:
                messages = json.load(file)
            except json.JSONDecodeError:
                messages = []  # 文件为空或者格式不正确时，初始化为空列表

        # 在现有的数据上添加新的站内信
        messages.append(new_message)
    else:
        # 如果文件不存在，初始化空列表并添加新站内信
        messages = [new_message]

    # 将更新后的数据写回到文件
    with open(MAIL_DIR, 'w', encoding='utf-8') as file:
        json.dump(messages, file, ensure_ascii=False, indent=4)

    return {"message": "站内信发送成功"}



@api_admin.post("/get_message", description="查看站内信")
async def send_message(token : str):
    current_user = get_current_user(token)


    file_path = os.path.join('./static', 'mail.json')
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            messages = json.load(file)
    except json.JSONDecodeError:
            messages = []  # 如果文件格式不正确，则返回空列表
            return ResponseModel.fail("暂无站内信")
    return ResponseModel.success("返回站内信成功", {"messages": messages})



