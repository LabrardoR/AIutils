"""
utils/redis.py
redis工具类
"""
import redis

from app.secret import SERVER_ADDRESS, REDIS_PASSWORD


# 配置 Redis 连接
def get_redis() -> redis.StrictRedis:
    redis_conn = redis.StrictRedis(host=SERVER_ADDRESS, port=6379, db=2, password=REDIS_PASSWORD, decode_responses=True)
    return redis_conn