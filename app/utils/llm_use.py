from pathlib import Path
from fastapi.responses import StreamingResponse
from typing import AsyncGenerator
from app.config.constant import REDIS_AI_CHAT_SELECTED_TYPE, REDIS_AI_CHAT_DIALOGUE_NAME, REDIS_AI_CHAT_NEW_DIALOGUE, REDIS_AI_CHAT_TOKEN_CONSUMPTION
from app.llm import ChatStrategy
from app.llm.strategy import ChatStrategySelector
import json
import os
import datetime
from app.utils.redis import get_redis

redis_client = get_redis()

class Pipeline:
    def __init__(self, chat_strategy: ChatStrategy):
        self.chat_strategy = chat_strategy
        self.messages = []
        self.model = None  # 添加模型属性
        self.history_file = None  # 添加历史文件属性
        self.memory = []  # 添加记忆属性

    async def run(self, type: str, message: str, phone: str, user_id: str) -> AsyncGenerator[str, None]:
        """流式生成器"""
        self.select_memory(user_id)  # 检查是否加载记忆
        if not self.memory:  # 如果没有加载记忆，则创建新会话文件
            self.create_history_file(phone)

        # 执行模型选择和对话
        self.select_model(type)
        my_msg = message
        self.messages.append({"role": "user", "content": my_msg})

        async for AI_msg, tokens in self.chat_strategy.chat(self.messages, self.model):
            # 输出到前端
            yield AI_msg  # 使用 yield 返回流式输出

            # 同步记录操作
            try:
                # 记录消息到 self.messages
                self.messages.append({"role": "assistant", "content": AI_msg})

                # 记录 Token 消耗
                self.record_tokens(tokens, user_id)

                # 更新历史文件
                self.update_history_file()
            except Exception as e:
                # 捕获记录异常，避免影响流式响应
                print(f"Error during logging: {e}")

    def select_memory(self, user_id: str):
        """选择记忆文件"""
        result = redis_client.get(REDIS_AI_CHAT_NEW_DIALOGUE + str(user_id))

        if result == '0':
            self.load_memory_file(user_id)
            if self.memory:
                self.messages = self.memory
                self.history_file = self.memory_file
                print("记忆已加载。")
            else:
                print("没有可用的记忆文件。")
        else:
            print("未使用记忆功能。")

    def load_memory_file(self, user_id: str):
        """加载记忆文件"""
        history_dir = Path(__file__).resolve().parent.parent.parent / 'history'  # 使用 pathlib 获取 history 目录

        if redis_client.get(REDIS_AI_CHAT_NEW_DIALOGUE + user_id) == '0':
            # 获取旧会话名称
            file_name = redis_client.get(REDIS_AI_CHAT_DIALOGUE_NAME + user_id)
            print("llm_user: file_name: " + file_name)

            self.memory_file = os.path.join(history_dir, file_name)
            with open(self.memory_file, 'r', encoding='utf-8') as f:
                self.memory = json.load(f)
            print(f"已加载记忆文件: {file_name}")
        else:
            print("未能正确加载旧会话。")

    def create_history_file(self, phone: str):
        """创建历史会话文件"""
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        history_dir = Path(__file__).resolve().parent.parent.parent / 'history'
        if not os.path.exists(history_dir):
            os.makedirs(history_dir)
        self.history_file = os.path.join(history_dir, f"{phone}_{timestamp}.json")
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(self.messages, f, ensure_ascii=False, indent=4)

    def update_history_file(self):
        """更新历史会话文件"""
        if self.history_file:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.messages, f, ensure_ascii=False, indent=4)

    def select_model(self, type: str):
        """选择模型"""
        self.model = type
        if self.model == "1":
            self.model = "gpt-4o-mini-2024-07-18"
        elif self.model == "2":
            self.model = "gpt-3.5-turbo"
        else:
            print("无效的选择，默认使用 gpt-4o-mini-2024-07-18")
            self.model = "gpt-4o-mini-2024-07-18"

    def record_tokens(self, tokens, user_id: str):
        """记录每个用户的 token 消耗情况"""
        result = redis_client.get(REDIS_AI_CHAT_TOKEN_CONSUMPTION + str(user_id))
        if not result:
            redis_client.set(REDIS_AI_CHAT_TOKEN_CONSUMPTION + str(user_id), tokens)
        else:
            result = int(result)
            redis_client.set(REDIS_AI_CHAT_TOKEN_CONSUMPTION + str(user_id), tokens + result)


def Send(type: str, message: str, phone: str, user_id: str) -> StreamingResponse:
    """调用管道处理流式响应"""
    chat_type = "1"  # 可以根据需要选择策略
    strategy_type = "OpenAIChat" if chat_type == "1" else "ZhipuChat"

    config = {
        "openai": {"enable": chat_type == "1"},
        "zhipu": {"enable": chat_type == "2"}
    }

    selector = ChatStrategySelector(config)
    chat_strategy = selector.select_strategy(strategy_type)
    pipeline = Pipeline(chat_strategy)

    # 使用 StreamingResponse 返回流式生成的内容
    return StreamingResponse(pipeline.run(type, message, phone, user_id), media_type="text/event-stream")
