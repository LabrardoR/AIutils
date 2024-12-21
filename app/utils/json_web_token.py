import logging
from fastapi import Request

import jwt
from datetime import datetime, timedelta
from typing import Dict

from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer


from app.models import User
from app.secret import JWT_SECRET_KEY

SECRET_KEY = JWT_SECRET_KEY  # 更改为更安全的密钥
ALGORITHM = 'HS256'

# 生成 JWT Token
def create_jwt(current_user: User):
    # 设置有效期
    expiration = datetime.now() + timedelta(days=30)  # 七天过期
    payload = {
        "user_id": str(current_user.user_id),
        "account" : current_user.account,
        "username" : current_user.username,
        "phone": current_user.phone,
        "email": current_user.email,
        "gender": current_user.gender,
        "points" : current_user.points,
        "photo_url": current_user.photo_url,
        "invitation_code" : current_user.invitation_code,
        "identify" : current_user.identify
    }

    headers = {"alg": ALGORITHM, "typ": "JWT"}

    # 生成 token
    token = jwt.encode(payload, SECRET_KEY, algorithm=ALGORITHM, headers=headers)
    print(f"Generated JWT: {token}")
    return token

# 解密 JWT Token 并验证
def decode_jwt(token: str):
    try:
        # 解码 JWT, 并验证签名
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        logging.debug(f"Decoded JWT payload: {payload}")
        return payload
    except jwt.ExpiredSignatureError:
        logging.debug("Token 已过期!")
    except jwt.InvalidTokenError:
        logging.debug("Token 无效!")
    return None

# 提取 token 函数
def get_jwt_from_header(request: Request):
    authorization: str = request.headers.get("Authorization")
    if not authorization:
        raise HTTPException(status_code=403, detail="Token不存在或已丢失")
    print("authorization:" + authorization)
    return authorization
