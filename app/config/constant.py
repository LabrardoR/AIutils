"""
constant.py
用于存放一些可能会经常被修改的常量
"""

ADMIN_ROLE = 3


GPT_ = 1


# 用于在 Redis 中区分存储的数据是属于哪一业务
REDIS_USER_REGISTER_CODE = 'user:register:code:'
REDIS_USER_LOGIN_CODE = 'user:login:code:'
REDIS_USER_RESET_CODE = 'user:reset:code:'
REDIS_AI_CHAT_SELECTED_TYPE = 'ai:chat:type:' # 选择的语言模型
REDIS_AI_CHAT_NEW_DIALOGUE = 'ai:chat:new:dialogue:'# 创建新对话
REDIS_AI_CHAT_DIALOGUE_NAME = 'ai:chat:dialogue:name:' # 使用的历史对话
REDIS_AI_CHAT_TOKEN_CONSUMPTION = 'ai:chat:token:consumption:' # Token消耗情况