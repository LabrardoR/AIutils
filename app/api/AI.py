"""
AI.py
调用AI相关接口
"""
import json
import os
from datetime import datetime, timedelta

from fastapi.responses import StreamingResponse, FileResponse
from fastapi import APIRouter, HTTPException, Depends, Request, Body, UploadFile, File
from app.config.constant import REDIS_USER_REGISTER_CODE, REDIS_AI_CHAT_SELECTED_TYPE, REDIS_AI_CHAT_NEW_DIALOGUE, \
    REDIS_AI_CHAT_DIALOGUE_NAME, REDIS_AI_CHAT_TOKEN_CONSUMPTION, ADMIN_ROLE, MODEL_MAP
from app.config.prompt.prompt_code_helper import code_helper
from app.config.prompt.prompt_data_analyze import data_analyze
from app.config.prompt.prompt_teaching import teaching
from app.config.prompt.prompt_paper_writer import paper_writer
from app.config.prompt.prompt_file_analyze import file_analyze
from app.config.prompt.prompt_translator import translator
from app.models.User import User
from app.schemas.AI import StartChatRequest, SendMessageRequest, NewDialogueRequest
from app.utils.redis import get_redis
from app.utils.user import get_current_user, get_code, check_code
from app.utils.llm_use import Send
from app.utils.mindmap.summary import Summary
from app.utils.mindmap.draw import main_from_string
from PyQt5.QtWidgets import QApplication
from uuid import uuid4
from app.utils.upload.uploadPicture import PictureUploader
from app.utils.upload.strategy_selector import StrategySelector

# 生成路由对象
api_ai = APIRouter()

redis_client = get_redis()

#    # 存储验证码到Redis中
#    result = redis_client.set(REDIS_PATH + phone, str(code), ex=300)  # 过期时间五分钟

@api_ai.get("/set_type/{type}", description="选择语言模型，1:4o-mini，2:3.5-turbo，3:gpt-4o，4:gpt-4-turbo")
async def get_ai_type(type : int, token: str):

    current_user = get_current_user(token)

    language_model = MODEL_MAP.get(str(type), "gpt_4o_mini")
    if str(type) not in MODEL_MAP:
        return {"message": "不支持的语言模型"}

    result = redis_client.set(REDIS_AI_CHAT_SELECTED_TYPE + str(current_user.user_id), type)
    return {f"message": f"设置语言模型为{language_model}！"}

@api_ai.post("/new_dialogue", description="是否创建新会话，select==0不创建，==1创建，如果使用旧会话，需要传入旧会话名称")
async def get_memory(new_dialogue_request : NewDialogueRequest, token: str):
    current_user = get_current_user(token)
    select = new_dialogue_request.select
    file_name = new_dialogue_request.file_name

    if select == 0: # 不创建新会话
        # 检查文件是否合法
        file_path = await is_file_exist(current_user.phone, file_name)
        if file_name is None:
            raise HTTPException(status_code=400, detail="需要传入会话名称")
        # 将 0（使用旧会话）写入Redis
        _ = redis_client.set(REDIS_AI_CHAT_NEW_DIALOGUE + str(current_user.user_id), 0)
        # 将会话名称写入 Redis
        _ = redis_client.set(REDIS_AI_CHAT_DIALOGUE_NAME + str(current_user.user_id), file_name)
        return {"message" : "不创建新会话"}
    else: # 创建新对话
        result = redis_client.set(REDIS_AI_CHAT_NEW_DIALOGUE + str(current_user.user_id), 0)
        # todo 创建文件
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        history_dir = './static/history'
        if not os.path.exists(history_dir):
            os.makedirs(history_dir)
        file_name = f"{current_user.phone}_{timestamp}.json"

        history_file = os.path.join(history_dir, file_name)

        # 更新Redis中的对话名称
        result = redis_client.set(REDIS_AI_CHAT_DIALOGUE_NAME + str(current_user.user_id), file_name)
        print(f"已更新Redis中的对话名称: {file_name}")

        return {"message" : "创建新会话"}



@api_ai.get("/get_dialogue_list", description="获取所有历史会话列表")
async def get_all_dialogues(token: str):
    current_user = get_current_user(token)
    # 获取当前用户手机号
    phone = current_user.phone
    history_dir = './static/history'
    summary_dir = './static/conversation_summary'
    print("目录:" + str(history_dir))
    if not os.path.exists(history_dir):
        raise HTTPException(status_code=404, detail="历史记录目录不存在")

    # 查找所有以 phone 开头的文件
    files = [f for f in os.listdir(history_dir) if f.startswith(str(phone)) and f.endswith('.json')]
    
    summary_map = {}
    for f in os.listdir(summary_dir):
        fname = f.replace('_summary', '')
        if fname.startswith(str(phone)):
            summary_info = ""
            try:
                with open(os.path.join(summary_dir, f), 'r', encoding='utf-8') as file:
                    summary_info = file.read()
            except BaseException:
                pass
            summary_map[fname] = summary_info

    if not files:
        raise HTTPException(status_code=404, detail="没有找到历史会话文件")

    # 返回文件名列表
    return {
        "phone": phone, 
        "files": files,
        "summarys": summary_map
    }


@api_ai.get("/get_dialogue/{file_name}", description="获取当前用户某一具体历史会话")
async def get_dialogue(file_name: str,token: str):
    current_user = get_current_user(token)
    # 获取当前用户手机号
    phone = current_user.phone

    file_path = await is_file_exist(phone, file_name)

    # 读取文件内容
    try:
        with open(file_path, 'r', encoding='utf-8') as file:
            content = json.load(file)
    except json.JSONDecodeError:
        raise HTTPException(status_code=500, detail="文件内容解析失败")

    # 返回文件内容
    return {"file_name": file_name, "content": content}

@api_ai.get("/delete_dialogue/{file_name}", description="删除当前用户某一历史会话")
async def delete_dialogue(file_name: str,token: str):
    current_user = get_current_user(token)
    # 获取当前用户手机号
    phone = current_user.phone
    history_dir = './static/history'
    file_path = await is_file_exist(phone, file_name)

    try:
        # 彻底删除该文件
        os.remove(file_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"删除文件失败: {str(e)}")

    # 返回响应信息
    return {"message": f"会话 {file_name} 已成功删除"}


@api_ai.post("/send_message", description="向AI提问")
async def send_message(send_message_request : SendMessageRequest,token: str):
    current_user = get_current_user(token)
    message = send_message_request.message
    prompt_type = send_message_request.prompt_type

    prompt = ""
    if prompt_type == "data_analyze":
        prompt = data_analyze
    elif prompt_type == "code_helper":
        prompt = code_helper
    elif prompt_type == "teaching":
        prompt = teaching
    elif prompt_type == "paper_writer":
        prompt = paper_writer
    elif prompt_type == "file_analyze":
        prompt = file_analyze
    elif prompt_type == "translator":
        prompt = translator
    else:
        prompt = ""


    if message is None:
        raise HTTPException(status_code=400, detail="信息不得为空！")

    type = redis_client.get(REDIS_AI_CHAT_SELECTED_TYPE + str(current_user.user_id))
    # 如果未设置，默认将语言模型设为 "1"
    if not type or type not in ["1", "2", "3", "4", "5"]:
        type = "1"

    phone = current_user.phone
    if send_message_request.stream:
        async def stream_response():
            async for chunk in Send(type, message, prompt, phone, str(current_user.user_id), stream=True):
                if chunk is not None:
                    yield chunk
        return StreamingResponse(stream_response(), media_type="text/event-stream")
    else:
        result = Send(type, message, phone, str(current_user.user_id))
        return result
    result = Send(type, message, prompt, phone, str(current_user.user_id))
    return {"response" : result}


@api_ai.get("/consumption", description="查看当前用户token消耗情况")
async def get_consumption(token: str):
    current_user = get_current_user(token)
    tokens = {}
    for model_id, model_name in MODEL_MAP.items():
        key = REDIS_AI_CHAT_TOKEN_CONSUMPTION + f"{model_name}:{current_user.user_id}"
        token_count = redis_client.get(key)
        tokens[model_name] = int(token_count) if token_count else 0

    return {
        "message": f"用户{current_user.phone}的token消耗情况如下",
        "tokens": tokens
    }

@api_ai.get("/consumption_all", description="查看全部用户token消耗情况")
async def get_consumption_all(token: str):
    current_user = get_current_user(token)
    if current_user.identify != ADMIN_ROLE:
        raise HTTPException(status_code=401, detail="无权限！")

    user_list = await User.filter().all()

    # 用于存储所有用户的 token 消耗情况
    consumption_data = []

    for user in user_list:
        user_consumption = {
            "user_id": str(user.user_id),
            "username": user.username,
            "tokens": {}
        }
        for model_id, model_name in MODEL_MAP.items():
            key = REDIS_AI_CHAT_TOKEN_CONSUMPTION + f"{model_name}:{user.user_id}"
            token_count = redis_client.get(key)
            user_consumption["tokens"][model_name] = int(token_count) if token_count else 0
        consumption_data.append(user_consumption)

    return {"data": consumption_data}

@api_ai.post("/generate_mindmap", description="生成思维导图")
async def generate_mindmap(token : str ,text: str = Body(..., embed=True)):
    current_user = get_current_user(token)
    try:
        app = QApplication.instance() or QApplication([])
        chat_instance = Summary()
        
        try:
            md_result = chat_instance.generate_markdown(text)
            if not isinstance(md_result, str):
                raise ValueError("Markdown生成结果必须是字符串类型")
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Markdown生成失败: {str(e)}"
            )
            
        # 修改存储路径为根目录下的mindmaps，并按账号和时间命名
        mindmaps_dir = './mindmaps'
        if not os.path.exists(mindmaps_dir):
            os.makedirs(mindmaps_dir)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        output_filename = f"{current_user.phone}_{timestamp}.png"
        output_path = os.path.join(mindmaps_dir, output_filename)
        
        try:
            main_from_string(md_result, os.path.splitext(output_path)[0])
            
            if not os.path.exists(output_path):
                raise FileNotFoundError("思维导图文件未生成")
                
            return FileResponse(
                output_path,
                media_type="image/png",
                filename="mindmap.png",
                headers={
                    "Access-Control-Allow-Origin": "*",
                    "Access-Control-Expose-Headers": "Content-Disposition"
                }
            )
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"思维导图生成过程错误: {str(e)}"
            )
        
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"生成思维导图失败: {str(e)}"
        )

@api_ai.post("/upload_file", description="上传文件到指定历史会话并返回描述")
async def upload_file(token: str, file_name: str = Body(default=None), file: UploadFile = File(...)):
    try:
        current_user = get_current_user(token)
        
        # 如果file_name为空，创建新的历史记录文件
        if not file_name:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            history_dir = './static/history'
            if not os.path.exists(history_dir):
                os.makedirs(history_dir)
            file_name = f"{current_user.phone}_{timestamp}.json"
            file_path = os.path.join(history_dir, file_name)
            # 创建新的空历史记录
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump([], f)
        else:
            file_path = await is_file_exist(current_user.phone, file_name)
        
        # 验证文件类型
        file_ext = os.path.splitext(file.filename)[1].lower()
        allowed_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.txt', '.md', '.doc', '.docx', '.pdf'}
        if file_ext not in allowed_extensions:
            raise HTTPException(status_code=400, detail="不支持的文件类型")
        
        # 确保上传目录存在
        upload_dir = "files"
        os.makedirs(upload_dir, exist_ok=True)
        
        # 生成安全的文件名
        safe_filename = f"{uuid4().hex}{file_ext}"
        save_path = os.path.join(upload_dir, safe_filename)
        
        # 保存文件并限制大小
        file_content = await file.read()
        if len(file_content) > 10 * 1024 * 1024:  # 10MB限制
            raise HTTPException(status_code=400, detail="文件大小超过限制")
            
        with open(save_path, "wb") as f:
            f.write(file_content)

        try:
            # 使用策略选择器选择合适的文件处理类
            strategy_selector = StrategySelector()
            uploader = strategy_selector.get_uploader(file_ext)
            description = await uploader.analyze_content(save_path)
            
            # 更新历史记录
            try:
                with open(file_path, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    
                # 添加新的消息记录
                data.append({
                    "role": "upload",
                    "content": description,
                    "file_path": f"/files/{safe_filename}",
                    "timestamp": datetime.now().isoformat()
                })
                
                # 安全写入文件
                temp_file = f"{file_path}.tmp"
                with open(temp_file, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=4)
                os.replace(temp_file, file_path)
                
            except json.JSONDecodeError:
                raise HTTPException(status_code=500, detail="历史记录文件损坏")
                
            return {
                "message": "上传成功",
                "file_name": file_name,  # 返回文件名，特别是在新创建的情况下
                "description": description,
                "file_url": f"/files/{safe_filename}"
            }
            
        except Exception as e:
            # 清理失败的上传
            if os.path.exists(save_path):
                os.remove(save_path)
            raise HTTPException(status_code=500, detail=f"文件处理失败: {str(e)}")
            
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"上传处理失败: {str(e)}")

async def is_file_exist(phone : str, file_name : str):
    history_dir = './static/history'  # 假设历史文件存储在 history 目录下
    # 检查文件名是否以当前手机号开头
    if not file_name.split('_')[0] == str(phone):
        raise HTTPException(status_code=403, detail="无权访问该文件")

    # 构建文件路径
    file_path = os.path.join(history_dir, file_name)

    # 检查文件是否存在
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="文件不存在")
    return file_path


