#-*- coding:utf-8 -*-
from fastapi import Depends

from app.api.user import redis
from app.config.db_config import REDIS_AI_CHAT_SELECTED_TYPE, REDIS_AI_CHAT_DIALOGUE_NAME, REDIS_AI_CHAT_NEW_DIALOGUE
from app.llm import ChatStrategy
from app.llm.strategy import ChatStrategySelector
import json
import os
import datetime
from fastapi import Request
from app.models import User
from app.utils.redis import get_redis
from app.utils.user import get_current_user

redis_client = get_redis()

class Pipeline:
    def __init__(self, chat_strategy: ChatStrategy):
        self.chat_strategy = chat_strategy
        self.messages = []
        self.model = None  # 添加模型属性
        self.history_file = None  # 添加历史文件属性
        self.memory = []  # 添加记忆属性

    def run(self, type, message, phone, user_id):
        self.select_memory(user_id)  # 检查是否加载记忆
        if not self.memory:  # 如果没有加载记忆，则创建新会话文件
            self.create_history_file(phone)

        # 执行模型选择和对话
        self.select_model(type)
        my_msg = message
        self.messages.append({"role": "user", "content": my_msg})
        AI_msg, tokens = self.chat_strategy.chat(self.messages, self.model)
        print("AI：", AI_msg)
        self.messages.append({"role": "assistant", "content": AI_msg})
        self.record_tokens(tokens)
        self.update_history_file()
        return AI_msg

    def select_memory(self, user_id):
        # 不创建新会话
        result = redis_client.get(REDIS_AI_CHAT_NEW_DIALOGUE + str(user_id))
        print("result:" + str(result))
        if result == '0':
            use_memory = 'y'
        else:
            use_memory = 'n'
        if use_memory.lower() == 'y':
            self.load_memory_file(user_id)  # 选择记忆文件
            if self.memory:
                self.messages = self.memory  # 使用记忆文件中的内容
                self.history_file = self.memory_file  # 使用记忆文件作为历史文件
                print("记忆已加载。")
            else:
                print("没有可用的记忆文件。")
        else:
            print("未使用记忆功能。")

    def load_memory_file(self, user_id):
        history_dir = './history'
        # 如果不创建新会话
        if redis_client.get(REDIS_AI_CHAT_NEW_DIALOGUE + user_id) == '0':
            # 获取旧会话名称
            file_name = redis_client.get(REDIS_AI_CHAT_DIALOGUE_NAME + user_id)

            print("llm_user: file_name: " + file_name)

            self.memory_file = os.path.join(history_dir, file_name)
            with open(self.memory_file, 'r', encoding='utf-8') as f:
                self.memory = json.load(f)
            print(f"已加载记忆文件: {file_name}")
            print("文件里面有:" + self.memory_file)
        else:
            print("未能正确加载旧会话。")

    def create_history_file(self, phone):
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        history_dir = './history'
        if not os.path.exists(history_dir):
            os.makedirs(history_dir)
        self.history_file = os.path.join(history_dir,  f"{phone}_{timestamp}.json")
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(self.messages, f, ensure_ascii=False, indent=4)

    def update_history_file(self):
        if self.history_file:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.messages, f, ensure_ascii=False, indent=4)

    def select_model(self, type):
        # self.model = input("选择模型 (1: gpt-4o-mini-2024-07-18, 2: gpt-3.5-turbo): ")
        self.model = type
        if self.model == "1":
            self.model = "gpt-4o-mini-2024-07-18"
        elif self.model == "2":
            self.model = "gpt-3.5-turbo"
        else:
            print("无效的选择，默认使用 gpt-4o-mini-2024-07-18")
            self.model = "gpt-4o-mini-2024-07-18"

    def create_chat_messages(self, user_msg):
        prompt = "Your prompt here"
        characteristics = {
            "role": "assistant",
            "personality": "friendly",
            "knowledge_base": "general",
            "preferences": "helpful"
        }

        self.messages = [
            {"role": "system", "content": prompt},
            {"role": "system", "content": json.dumps(characteristics)},
            {"role": "user", "content": user_msg}
        ]
        return self.messages

    def record_tokens(self, tokens):
        tokens_file = './app/tokens/tokens_usage.json'
        if os.path.exists(tokens_file):
            with open(tokens_file, 'r') as f:
                data = json.load(f)
        else:
            data = []

        data.append({"tokens": tokens})

        with open(tokens_file, 'w') as f:
            json.dump(data, f, ensure_ascii=False, indent=4)


def Send(type : str, message : str, phone : str, user_id : str):
    # todo chat_type = input("选择聊天类型 (1: OpenAI, 2: Zhipu): ")
    chat_type = "1"
    if chat_type == "1":
        strategy_type = "OpenAIChat"
    elif chat_type == "2":
        strategy_type = "ZhipuChat"
    else:
        print("无效的选择，默认使用 OpenAI")
        strategy_type = "OpenAIChat"

    config = {
        "openai": {"enable": chat_type == "1"},
        "zhipu": {"enable": chat_type == "2"}
    }

    selector = ChatStrategySelector(config)
    chat_strategy = selector.select_strategy(strategy_type)
    pipeline = Pipeline(chat_strategy)
    return pipeline.run(type, message, phone, user_id)



if __name__ == "__main__":
    Send('2', "你是什么语言模型")