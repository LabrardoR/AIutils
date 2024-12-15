"""
AI.py
调用AI相关接口
"""
import json
import os
from datetime import datetime, timedelta
from typing import Optional

from anyio import current_time
from fastapi import APIRouter, HTTPException, Depends, Request, Response
from fastapi.responses import StreamingResponse
from openai import files
from tortoise import Tortoise
from fastapi import APIRouter, HTTPException, Depends, Request

from app.config.db_config import REDIS_USER_REGISTER_CODE, REDIS_AI_CHAT_SELECTED_TYPE, REDIS_AI_CHAT_NEW_DIALOGUE, REDIS_AI_CHAT_DIALOGUE_NAME
from app.models.CAKEY import CAKEY
from app.models.Role import RoleEnum
from app.models.User import User
from app.models.UserRole import UserRole
from app.schemas.AI import StartChatRequest, SendMessageRequest, NewDialogueRequest
from app.utils.redis import get_redis
from app.utils.user import get_current_user, get_code, check_code
from app.schemas.purchase import PurchaseVIPRequest, PurchasePointsRequest, CAKEYRequest
from llm_use import Send

# 生成路由对象
api_ai = APIRouter()

redis_client = get_redis()

#    # 存储验证码到Redis中
#    result = redis_client.set(REDIS_PATH + phone, str(code), ex=300)  # 过期时间五分钟

@api_ai.get("/set_type/{type}", description="选择语言模型，目前规定只能选择数字1和2，分别为4o-mini和3.5-turbo")
async def get_ai_type(type : int, request: Request, current_user: User = Depends(get_current_user)):
    if type != 1 and type != 2:
        return {"message": "不支持的语言模型"}

    result = redis_client.set(REDIS_AI_CHAT_SELECTED_TYPE + str(current_user.user_id), type)
    return {"message": "设置语言模型成功！"}



@api_ai.post("/new_dialogue", description="是否创建新会话，select==0不创建，==1创建，如果使用旧会话，需要传入旧会话名称")
async def get_memory(new_dialogue_request : NewDialogueRequest, request : Request, current_user: User = Depends(get_current_user)):
    select = new_dialogue_request.select
    file_name = new_dialogue_request.file_name
    # todo 检验该会话是否合法
    if select == 0: # 不创建新会话
        if file_name is None:
            raise HTTPException(status_code=400, detail="需要传入会话名称")
        # 将 0（使用旧会话）写入Redis
        result = redis_client.set(REDIS_AI_CHAT_NEW_DIALOGUE + str(current_user.user_id), 0)
        # 将会话名称写入 Redis
        result2 = redis_client.set(REDIS_AI_CHAT_DIALOGUE_NAME + str(current_user.user_id), file_name)
        return {"message" : "不创建新会话"}
    if select == 1: # 创建新对话
        result = redis_client.set(REDIS_AI_CHAT_NEW_DIALOGUE + str(current_user.user_id), 1)
        return {"message" : "创建新会话"}
    else:
        result = redis_client.set(REDIS_AI_CHAT_NEW_DIALOGUE + str(current_user.user_id), 1)
        return {"message": "创建新会话"}

@api_ai.get("/get_dialogue_list", description="获取所有历史会话列表")
async def get_all_dialogues(current_user: User = Depends(get_current_user)):
    # 获取当前用户手机号
    phone = current_user.phone
    history_dir = Path(__file__).resolve().parent.parent.parent / 'history'  # 使用 pathlib 获取 history 目录
    print("目录:" + str(history_dir))
    if not os.path.exists(history_dir):
        raise HTTPException(status_code=404, detail="历史记录目录不存在")

    # 查找所有以 phone 开头的文件
    files = [f for f in os.listdir(history_dir) if f.startswith(str(phone)) and f.endswith('.json')]

    if not files:
        raise HTTPException(status_code=404, detail="没有找到历史会话文件")

    # 返回文件名列表
    return {"phone": phone, "files": files}


@api_ai.get("/get_dialogue/{file_name}", description="获取当前用户某一具体历史会话")
async def get_dialogue(file_name: str, current_user: User = Depends(get_current_user)):
    # 获取当前用户手机号
    phone = current_user.phone
    history_dir = './history'  # 假设历史文件存储在 history 目录下

    # 检查文件名是否以当前手机号开头
    if not file_name.split('_')[0] == str(phone):
        raise HTTPException(status_code=403, detail="无权访问该文件")

    # 构建文件路径
    file_path = os.path.join(history_dir, file_name)

    # 检查文件是否存在
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="文件不存在")

    # 读取文件内容
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = json.load(file)
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="文件内容解析失败")

    # 返回文件内容
    return {"file_name": file_name, "content": content}

@api_ai.get("/delete_dialogue/{file_name}", description="删除当前用户某一历史会话")
async def delete_dialogue(file_name: str, current_user: User = Depends(get_current_user)):
    # 获取当前用户手机号
    phone = current_user.phone
    history_dir = Path(__file__).resolve().parent.parent.parent / 'history'  # 使用 pathlib 获取 history 目录
    file_path = await file_is_exist(phone, file_name)

    try:
        # 彻底删除该文件
        os.remove(file_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除文件失败: {str(e)}")

    # 返回响应信息
    return {"message": f"会话 {file_name} 已成功删除"}



@api_ai.post("/send_message", description="向AI提问（非流式输出）")
async def send_message(send_message_request : SendMessageRequest, request: Request,current_user: User = Depends(get_current_user)):
    message = send_message_request.message
    if message is None:
        raise HTTPException(status_code=400, detail="信息不得为空！")

    type = redis_client.get(REDIS_AI_CHAT_SELECTED_TYPE + str(current_user.user_id))
    # 如果未设置，默认将语言模型设为 "1"
    if not type:
        type = "1"

    phone = current_user.phone
    print(phone)

    if send_message_request.stream:
        async def stream_response():
            async for chunk in Send(type, message, phone, str(current_user.user_id), stream=True):
                if chunk is not None:
                    yield chunk
        return StreamingResponse(stream_response(), media_type="text/event-stream")
    else:
        result = Send(type, message, phone, str(current_user.user_id))
        return result
    result = Send(type, message, phone, str(current_user.user_id))
    return {"response" : result}

@api_ai.post("/send_message_stream", description="向AI提问（流式输出）")
async def send_message_stream(send_message_request : SendMessageRequest, request: Request,current_user: User = Depends(get_current_user)):
    message = send_message_request.message
    phone = current_user.phone

    if message is None:
        raise HTTPException(status_code=400, detail="信息不得为空！")

    type = redis_client.get(REDIS_AI_CHAT_SELECTED_TYPE + str(current_user.user_id))
    # 如果未设置，默认将语言模型设为 "1"
    if not type:
        type = "1"

    return Send(type, message, phone, str(current_user.user_id))





@api_ai.post("/chat/stream")
async def stream_chat(send_message_request: SendMessageRequest, current_user: User = Depends(get_current_user)):
    message = send_message_request.message
    if message is None:
        raise HTTPException(status_code=400, detail="信息不得为空！")

    type = redis_client.get(REDIS_AI_CHAT_SELECTED_TYPE + str(current_user.user_id))
    if not type:
        type = "1"  # 默认使用 OpenAI

    # 创建消息
    messages = [{"role": "user", "content": message}]

    # 使用 OpenAIChat
    chat_strategy = OpenAIChat()

    return StreamingResponse(
        generate_stream_response(chat_strategy, messages),
        media_type="text/event-stream"
    )

async def generate_stream_response(chat_strategy, messages):
    """流式响应"""
    try:
        response = chat_strategy.client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=messages,
            stream=True
        )
        for chunk in response:
            content = chunk.choices[0].delta.content
            if content:
                yield f"data: {json.dumps({'content': content, 'done': False})}\n\n"

        # 发送完成标志
        yield f"data: {json.dumps({'content': '', 'done': True})}\n\n"
    except Exception as e:
        yield f"data: {json.dumps({'error': str(e)})}\n\n"




async def file_is_exist(phone : str, file_name : str):
    history_dir = './history'  # 假设历史文件存储在 history 目录下
    # 检查文件名是否以当前手机号开头
    if not file_name.split('_')[0] == str(phone):
        raise HTTPException(status_code=403, detail="无权访问该文件")

    # 构建文件路径
    file_path = os.path.join(history_dir, file_name)

    # 检查文件是否存在
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="文件不存在")
    return file_path



# @api_ai.post("/start_chat", description="传入语言模型、是否启动记忆功能、记忆文件编号三个参数直接开始对话")
# async def start_chat(start_chat_request : StartChatRequest, request: Request, current_user: User = Depends(get_current_user)):
#     return {" "}