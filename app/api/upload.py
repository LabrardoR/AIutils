"""
upload.py
上传文件相关接口，涉及到付款的接口先存在这里（还没完善）
"""
import os
import time

from fastapi import APIRouter, UploadFile

from app.models.User import User
from app.schemas.GeneralResponse import ResponseModel
from app.config.secret import config
from app.utils.json_web_token import create_jwt
from app.utils.user import get_current_user

# 生成路由对象
api_upload= APIRouter()


@api_upload.post("/profile_photo", description="上传/修改个人头像")
async def upload_profile_photo(file : UploadFile, token : str):
    current_user = get_current_user(token)
    phone = current_user.phone
    PROFILE_PHOTO_DIR = "./static/profile_photo"
    if not os.path.exists(PROFILE_PHOTO_DIR):
        os.makedirs(PROFILE_PHOTO_DIR)

    # 提取文件扩展名并重命名文件
    file_name, file_extension = os.path.splitext(file.filename)  # 获取文件名和扩展名

    print("file_extension: ", file_extension)
    new_name = f"{phone}{file_extension}"  # 使用新的文件名保留扩展名

    # 保存文件到指定目录
    file_path = await save_file(file, PROFILE_PHOTO_DIR, new_name)
    # todo
    url = f"http://{config.SERVER_HOST}:{config.SERVER_PORT}/profile_photo/{new_name}"

    await User.filter(user_id = current_user.user_id).update(photo_url = url)
    updated_user = await User.filter(user_id = current_user.user_id).first()
    token = create_jwt(updated_user)
    return ResponseModel.success("上传头像成功",{"token": token, "photo_url": url})

@api_upload.post("/attachment_image", description="上传对话时的附件图片，只有gpt_4o_mini才能上传图片")
async def upload_attachment_image(file : UploadFile, token : str):
    current_user = get_current_user(token)
    phone = current_user.phone
    ATTACHMENT_IMAGE_DIR = "./static/attachment_image"
    if not os.path.exists(ATTACHMENT_IMAGE_DIR):
        os.makedirs(ATTACHMENT_IMAGE_DIR)

    # 提取文件扩展名并重命名文件
    file_name, file_extension = os.path.splitext(file.filename)  # 获取文件名和扩展名

    print("file_extension: ", file_extension)
    new_name = f"{phone}_{int(time.time())}{file_extension}"  # 使用新的文件名保留扩展名
    # 保存文件到指定目录
    file_path = await save_file(file, ATTACHMENT_IMAGE_DIR, new_name)

    return ResponseModel.success("上传图片成功", {"image_path": file_path})



async def save_file(file, directory, new_name):

    global f
    if not os.path.exists(directory):
        os.makedirs(directory)

    file_path = os.path.join(directory, new_name)
    print("file_path:", file_path)

    try:
        f = open(file_path, mode='wb')
        data = await file.read()
        f.write(data)
        f.close()
    finally:
        if f:
            f.close()

    return file_path