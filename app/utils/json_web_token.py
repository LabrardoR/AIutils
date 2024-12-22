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

def decode_jwt(token: str):
    try:
        # 解码 JWT 并验证签名
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        logging.debug(f"Decoded JWT payload: {payload}")
        return payload
    except jwt.ExpiredSignatureError:
        logging.debug("Token 已过期!")
        raise HTTPException(status_code=401, detail="Token 已过期")
    except jwt.InvalidTokenError as e:
        logging.debug(f"Token 无效! 错误信息: {e}")
        raise HTTPException(status_code=401, detail="Token 无效")
    except Exception as e:
        logging.error(f"解码 JWT 时发生错误: {str(e)}")
        raise HTTPException(status_code=400, detail="无效的 Token")

