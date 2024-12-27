"""
constant.py
用于存放一些可能会经常被修改的常量
"""
from enum import Enum

ADMIN_ROLE = 3

class LargeLanguageModelEnum(Enum):
    GPT_4o_mini = 1
    GPT_3_5_turbo = 2
    GPT_4o = 3

MODEL_MAP = {
    1: "gpt_4o_mini",
    2: "gpt_3_5_turbo",
    3: "gpt_4o"
    3: "gpt_4o",
    4: "gpt_4_turbo",
    5: "claude_3_5_sonnet"
}

MODEL_DETAILS = {
    "1": "gpt-4o-mini-2024-07-18",
    "2": "gpt-3.5-turbo",
    "3": "gpt-4o-2024-11-20"
    "3": "gpt-4o-2024-11-20",
    "4":"gpt-4-turbo-2024-04-09",
    "5":"claude-3-5-sonnet-20241022"
}

# 用于在 Redis 中区分存储的数据是属于哪一业务
REDIS_USER_REGISTER_CODE = 'user:register:code:'
REDIS_USER_LOGIN_CODE = 'user:login:code:'
REDIS_USER_RESET_CODE = 'user:reset:code:'
REDIS_AI_CHAT_SELECTED_TYPE = 'ai:chat:selected:type:' # 选择的语言模型
REDIS_AI_CHAT_NEW_DIALOGUE = 'ai:chat:new:dialogue:'# 创建新对话
REDIS_AI_CHAT_DIALOGUE_NAME = 'ai:chat:dialogue:name:' # 使用的历史对话
REDIS_AI_CHAT_TOKEN_CONSUMPTION = 'ai:chat:token:consumption:' # Token消耗情况