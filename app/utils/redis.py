"""
utils/redis.py
redis工具类
"""
import redis

from app.config.secret import get_config



# 配置 Redis 连接
def get_redis() -> redis.StrictRedis:
    config = get_config()
    redis_conn = redis.StrictRedis(host=config.SERVER_HOST, port=config.REDIS_PORT, db=2, password=config.REDIS_PASSWORD, decode_responses=True)
    return redis_conn