"""
purchase.py
购买相关接口，涉及到付款的接口先存在这里（还没完善）
"""
from datetime import datetime, timedelta
from fastapi import APIRouter, HTTPException, Depends, Request, Response
from app.models.Role import RoleEnum
from app.models.User import User
from app.models.UserRole import UserRole
from app.utils.redis import get_redis
from app.utils.user import get_current_user, get_code, check_code
from app.schemas.purchase import PurchaseVIPRequest, PurchasePointsRequest

# 生成路由对象
api_pay = APIRouter()

@api_pay.post("/purchase_vip", description="购买会员")
async def purchase_vip(purchase_vip_request : PurchaseVIPRequest, request: Request, current_user: User = Depends(get_current_user)):
    days = purchase_vip_request.days
    type = RoleEnum[purchase_vip_request.type].value
    if not days or not type:
        raise HTTPException(status_code=400, detail="信息错误！")

    # todo 支付

    # 获取当前日期
    current_time = datetime.now()
    # 计算过期时间
    expire_time = current_time + timedelta(days=days)
    # 支付成功，写入数据库
    result = await UserRole.create(
        user_id = current_user.user_id,
        role_id = type,
        expire_time = expire_time
    )
    if not result:
        raise HTTPException(status_code=500, detail="服务器内部错误，支付失败")

    return {"message" : "支付成功"}


@api_pay.post("/purchase_points", description="购买积分")
async def purchase_points(purchase_point_request : PurchasePointsRequest, request: Request, current_user: User = Depends(get_current_user)):
    points = purchase_point_request.points
    if not points:
        raise HTTPException(status_code=400, detail="信息错误！")

    # todo 支付

    # 支付成功，写入数据库
    new_points = points + current_user.points
    result = await User.filter(user_id=current_user.user_id).update(points=new_points)
    if not result:
        raise HTTPException(status_code=500, detail="服务器内部错误，购买失败")

    return {"message": "支付成功"}


@api_pay.post("/check_cakey", description="验证密钥")
async def check_cakey(purchase_point_request: PurchasePointsRequest, request: Request,
                          current_user: User = Depends(get_current_user)):

    return {"message": "功能未完成"}