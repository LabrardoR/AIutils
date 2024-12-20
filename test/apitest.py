import logging


from app.api.user import redis
from app.config.constant import REDIS_AI_CHAT_SELECTED_TYPE
from app.secret import SERVER_ADDRESS, REDIS_PASSWORD


def get_redis() -> redis.StrictRedis:
    redis_conn = redis.StrictRedis(host=SERVER_ADDRESS, port=6379, db=2, password=REDIS_PASSWORD, decode_responses=True)
    return redis_conn

redis_client = get_redis()

language_model = redis_client.get(REDIS_AI_CHAT_SELECTED_TYPE + str("52691c66-f4cf-413c-b042-f0005344e040"))

if language_model:
    print(language_model)

else:
    print(0)

