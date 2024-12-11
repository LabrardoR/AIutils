from fastapi import APIRouter, HTTPException, Depends, Request, Response
from tortoise.exceptions import IntegrityError
from tortoise.expressions import Q
from app.models.User import User
from app.schemas.user import UserRegister, UserCodeLogin, UserPasswordLogin, UserReset, UserResponse, UserUpdate
from app.utils.redis import get_redis
from app.utils.user import get_current_user, get_code, check_code
from app.config import REDIS_USER_REGISTER_CODE, REDIS_USER_LOGIN_CODE, REDIS_USER_RESET_CODE
import hashlib

# 生成路由对象
api_pay = APIRouter()
redis = get_redis()

@api_pay.post("/purchase", description="购买会员")
async def purchase_VIP(request: Request, current_user: User = Depends(get_current_user)):

    return {"message" : "购买成功！"}

