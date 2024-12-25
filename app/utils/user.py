"""
utils/user.py
存放用户相关工具函数
"""
import logging

from fastapi import APIRouter, HTTPException, Depends, Request, Response

from app.config.constant import REDIS_USER_REGISTER_CODE, REDIS_USER_LOGIN_CODE, REDIS_USER_RESET_CODE
from app.models.User import User
import random
import time
import re

from app.schemas.user import UserResponse, UserData
from app.utils.json_web_token import decode_jwt
from app.utils.redis import get_redis
from app.utils.verification_code import SendSms

redis_client = get_redis()



# 获取当前用户信息
def get_current_user(token: str):
    # result = redis_client.get(token)
    # if result == 'expired':
    #     raise HTTPException(status_code=401, detail="Token 已失效")
    # 1. 解码JWT并获取数据
    data = decode_jwt(token)
    logging.debug("data:" + str(data))

    if not data:
        # 如果 token 无效或已过期，返回 401 错误
        raise HTTPException(status_code=401, detail="Token 无效或已过期，请重新登录")

    # 2. 将解码后的数据映射到 UserData
    try:
        current_user = UserData(**data)  # 解码后的字典直接传递给 UserData 构造函数
    except Exception as e:
        # 如果映射失败（例如数据不符合 UserData 的字段要求），抛出异常
        raise HTTPException(status_code=400, detail=f"用户数据映射失败: {str(e)}")

    # 3. 返回当前用户对象
    return current_user




async def get_code(phone: str, REDIS_PATH: str):
    # 验证手机号格式
    phone_regex = re.compile(r"^1[3-9]\d{9}$")
    if not phone_regex.match(phone):
        raise HTTPException(status_code=400, detail="手机号格式不正确！")

    # 获取当前时间戳（单位：毫秒）
    timestamp = int(time.time() * 1000)
    # 使用时间戳的一部分与随机数结合
    seed = timestamp + random.randint(0, 9999)
    # 生成随机验证码
    code = (seed % 900000) + 100000

    # 发送验证码
    # 注册
    # SMS_476785298
    # 登录
    # SMS_476855314
    # 重置密码
    # SMS_476695363
    if REDIS_PATH == REDIS_USER_REGISTER_CODE:
        await SendSms.exec(phone, 'SMS_476785298', str(code))
    elif REDIS_PATH == REDIS_USER_LOGIN_CODE:
        await SendSms.exec(phone, 'SMS_476855314', str(code))
    elif REDIS_PATH == REDIS_USER_RESET_CODE:
        await SendSms.exec(phone, 'SMS_476695363', str(code))


    # 存储验证码到Redis中
    result = redis_client.set(REDIS_PATH + phone, str(code), ex=300)  # 过期时间五分钟
    # todo 发送验证码到手机
    print(f"验证码发送到手机号 {phone}: {code}")
    return str(code)


# 验证码校验
async def check_code(code: str, phone: str, REDIS_PATH: str):
    redis_code = redis_client.get(REDIS_PATH + phone)
    print("check code")
    # 验证码校验
    if code != redis_code:
        raise HTTPException(status_code=400, detail="验证码错误！")
    ttl = redis_client.ttl(REDIS_PATH + phone)
    if ttl <= 0:
        raise HTTPException(status_code=400, detail="验证码已过期！")

    return True


# 创建一个映射函数
def map_user_to_user_response(user: User) -> UserResponse:
    return UserResponse(
        user_id=user.user_id,
        account=user.account,
        username=user.username,
        phone=user.phone,
        points=user.points,
        gender=user.gender,
        email=user.email,
        identify=user.identify,
        photo_url=user.photo_url,
        invitation_code=user.invitation_code
    )

