from pathlib import Path
from fastapi.responses import StreamingResponse
from typing import AsyncGenerator
from app.config.constant import REDIS_AI_CHAT_SELECTED_TYPE, REDIS_AI_CHAT_DIALOGUE_NAME, REDIS_AI_CHAT_NEW_DIALOGUE, \
    REDIS_AI_CHAT_TOKEN_CONSUMPTION, LargeLanguageModelEnum
from app.llm import ChatStrategy
from app.llm.strategy import ChatStrategySelector
import json
import os
import datetime
from fastapi import Request
from app.models import User
from app.models.Role import RoleEnum
from app.utils.redis import get_redis
from app.utils.user import get_current_user
from typing import Union, Generator

redis_client = get_redis()

class Pipeline:
    def __init__(self, chat_strategy: ChatStrategy):
        self.chat_strategy = chat_strategy
        self.messages = []
        self.model = None  # 添加模型属性
        self.history_file = None  # 添加历史文件属性
        self.memory = []  # 添加记忆属性

    async def run(self, type, message, phone, user_id, stream: bool = False):
        """
        Args:
            type: 语言模型
            message: 用户消息
            phone: 用户手机号
            user_id: 用户id
            stream: 是否流式，False默认非流式，True默认流式
        """
        # 检查是否加载记忆
        self.select_memory(user_id)

        # 如果没有记忆且不是继续对话模式，则创建新会话文件
        if not self.memory and redis_client.get(REDIS_AI_CHAT_NEW_DIALOGUE + str(user_id)) != '0':
            self.messages = []  # 先初始化消息列表
            self.create_history_file(phone, user_id)
        elif self.memory:
            # 如果有记忆，使用已存在的历史文件
            self.messages = self.memory
            # history_file 已经在 load_memory_file 中设置

        # 执行模型选择和对话
        self.select_model(type)
        my_msg = message
        self.messages.append({"role": "user", "content": my_msg})

        used_tokens = 0
        full_response = ""  # 用于收集完整的AI响应

        async for chunk, token in self.chat_strategy.chat(self.messages, self.model, stream):
            used_tokens += token
            full_response += chunk  # 累积响应内容
            yield chunk

        # 对话完成后，将AI的回复添加到消息历史
        self.messages.append({"role": "assistant", "content": full_response})

        # 更新历史文件，保存AI响应
        self.update_history_file()

        self.record_tokens(user_id, used_tokens)
        print("used_tokens: " + str(used_tokens))

    def select_memory(self, user_id):
        # 检查是否有选择的对话文件
        selected_file = redis_client.get(REDIS_AI_CHAT_SELECTED_TYPE + str(user_id))
        if selected_file and selected_file.endswith('.json'):
            # 如果有选择的对话文件，强制使用记忆模式
            redis_client.set(REDIS_AI_CHAT_NEW_DIALOGUE + str(user_id), '0')
            print(f"检测到选择的对话文件，启用记忆模式: {selected_file}")

        # 获取对话模式
        result = redis_client.get(REDIS_AI_CHAT_NEW_DIALOGUE + str(user_id))
        print("result:" + str(result))
        if result == '0':
            # 获取当前选择的对话文件名
            if selected_file and selected_file.endswith('.json'):  # 确保文件名有效
                # 更新对话名称为选择的文件
                redis_client.set(REDIS_AI_CHAT_DIALOGUE_NAME + str(user_id), selected_file)
                print(f"使用选择的对话文件: {selected_file}")
            else:
                print(f"警告：选择的文件名无效: {selected_file}")
                # 清除无效的选择
                redis_client.delete(REDIS_AI_CHAT_SELECTED_TYPE + str(user_id))

            self.load_memory_file(user_id)  # 选择记忆文件
            if self.memory:
                self.history_file = self.memory_file  # 使用记忆文件作为历史文件
                print("记忆已加载。")
            else:
                print("没有可用的记忆文件。")
        else:
            print("未使用记忆功能。")

    def load_memory_file(self, user_id: str):
        """加载记忆文件"""
        history_dir = Path(__file__).resolve().parent.parent.parent / 'history'  # 使用 pathlib 获取 history 目录
        try:
            # 获取指定的会话名称
            file_name = redis_client.get(REDIS_AI_CHAT_DIALOGUE_NAME + user_id)
            if not file_name:
                print("警告：Redis中没有找到对话名称")
                self.memory = []
                return
            # print("llm_user: file_name: " + file_name)

            # 确保使用正确的文件名
            selected_file = redis_client.get(REDIS_AI_CHAT_SELECTED_TYPE + str(user_id))
            if selected_file and selected_file.endswith('.json') and selected_file != file_name:
                file_name = selected_file
                print(f"使用选择的对话文件: {file_name}")

            self.memory_file = os.path.join(history_dir, file_name)

            # 检查文件是否存在
            if not os.path.exists(self.memory_file):
                print(f"警告：指定的历史文件不存在: {self.memory_file}")
                self.memory = []
                self.memory_file = None
                # 清除Redis中的对话记录和选择
                redis_client.delete(REDIS_AI_CHAT_DIALOGUE_NAME + user_id)
                redis_client.delete(REDIS_AI_CHAT_SELECTED_TYPE + str(user_id))
                redis_client.set(REDIS_AI_CHAT_NEW_DIALOGUE + user_id, '1')
                print("已重置对话状态")
                return

            # 如果文件存在，读取内容
            with open(self.memory_file, 'r', encoding='utf-8') as f:
                self.memory = json.load(f)
            print(f"已加载指定的历史文件: {file_name}")
            print("文件内容已加载: " + self.memory_file)

        except Exception as e:
            print(f"加载历史记录文件失败: {str(e)}")
            self.memory = []
            self.memory_file = None
            # 清除Redis中的对话记录
            redis_client.delete(REDIS_AI_CHAT_DIALOGUE_NAME + user_id)
            redis_client.set(REDIS_AI_CHAT_NEW_DIALOGUE + user_id, '1')

    def create_history_file(self, phone, user_id):
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        history_dir = Path(__file__).resolve().parent.parent.parent / 'history'
        if not os.path.exists(history_dir):
            os.makedirs(history_dir)

        file_name = f"{phone}_{timestamp}.json"
        self.history_file = os.path.join(history_dir, file_name)

        # 保存初始的空消息列表
        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.messages, f, ensure_ascii=False, indent=4)
            print(f"成功创建历史记录文件: {self.history_file}")

            # 更新Redis中的对话名称
            redis_client.set(REDIS_AI_CHAT_DIALOGUE_NAME + str(user_id), file_name)
            print(f"已更新Redis中的对话名称: {file_name}")

        except Exception as e:
            print(f"创建历史记录文件失败: {str(e)}")

    def update_history_file(self):
        if not self.history_file:
            print("警告：没有历史文件路径")
            return

        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.messages, f, ensure_ascii=False, indent=4)
            print(f"成功更新历史记录文件: {self.history_file}")
        except Exception as e:
            print(f"更新历史记录文件失败: {str(e)}")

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
    # todo 记录 token
    def record_tokens(self, user_id : str, tokens : int):
        # 查看用户使用的语言模型
        language_model = redis_client.get(REDIS_AI_CHAT_SELECTED_TYPE + str(user_id))
        if not language_model or language_model == '1':
            language_model = "gpt_4o_mini"
        elif language_model == '0':
            language_model = "gpt_3_5_turbo"
        # 查看之前是否记录过 token
        result = redis_client.get(REDIS_AI_CHAT_TOKEN_CONSUMPTION + language_model + ":" + str(user_id))

        # 没记录过
        if not result:
            redis_client.set(REDIS_AI_CHAT_TOKEN_CONSUMPTION + language_model + ":" + str(user_id), tokens)
        # 记录过
        else:
            result = int(result)
            redis_client.set(REDIS_AI_CHAT_TOKEN_CONSUMPTION + language_model + ":" + str(user_id), tokens + result)


async def Send(type : str, message : str, phone : str, user_id : str, stream: bool = False) -> Union[str, Generator[str, None, None]]:
    # 选择聊天类型 (1: OpenAI, 2: Zhipu)
    chat_type = "1"
    if chat_type == "1":
        strategy_type = "OpenAIChat"
    elif chat_type == "2":
        strategy_type = "ZhipuChat"


    config = {
        "openai": {"enable": chat_type == "1"},
        "zhipu": {"enable": chat_type == "2"}
    }

    selector = ChatStrategySelector(config)
    chat_strategy = selector.select_strategy(strategy_type)
    pipeline = Pipeline(chat_strategy)

    async for chunk in pipeline.run(type, message, phone, user_id, stream):
        yield chunk