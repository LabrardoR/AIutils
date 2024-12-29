import logging
from app.config.constant import REDIS_AI_CHAT_SELECTED_TYPE, REDIS_AI_CHAT_DIALOGUE_NAME, REDIS_AI_CHAT_NEW_DIALOGUE, \
    REDIS_AI_CHAT_TOKEN_CONSUMPTION, MODEL_MAP,MODEL_DETAILS
from app.utils.llm import ChatStrategy
from app.utils.llm.strategy import ChatStrategySelector
import json
import os
import datetime
from app.utils.redis import get_redis
from typing import Union, Generator

redis_client = get_redis()

class Pipeline:
    def __init__(self, chat_strategy: ChatStrategy):
        self.chat_strategy = chat_strategy
        self.messages = []
        self.model = None  # 添加模型属性
        self.history_file = None  # 添加历史文件属性
        self.memory = []  # 添加记忆属性

    async def run(self, type, message, prompt, phone, user_id, stream: bool = False):
        """
        Args:
            type: 语言模型
            message: 用户消息
            prompt: 提示词
            phone: 用户手机号
            user_id: 用户id
            stream: 是否流式，False默认非流式，True默认流式
        """
        # 检查是否加载记忆
        self.select_memory(user_id)
        
        is_new_conversation = True
        history_file_name = ""
        # 如果没有记忆且不是继续对话模式，则创建新会话文件
        if not self.memory and redis_client.get(REDIS_AI_CHAT_NEW_DIALOGUE + str(user_id)) == '0':
            self.messages = []  # 先初始化消息列表
            history_file_name = self.create_history_file(phone, user_id)
        elif self.memory:
            # 如果有记忆，使用已存在的历史文件
            self.messages = self.memory
            is_new_conversation = False
            # history_file 已经在 load_memory_file 中设置
        # 执行模型选择和对话
        self.select_model(type)
        if not self.messages:
            self.create_chat_messages(prompt, phone)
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
        
        # summary
        PROMPT = f"""
Here are a conversation between a user and an AI assistant. Please summary this conversation in 10 words.

Limit:
1. the output must be Chinese
2. Only output the summary, do not output any other information.
3. Don't add any punctuation marks.
{str(self.messages)}
"""
        if is_new_conversation:
            summary_result = ""
            async for chunk, token in self.chat_strategy.chat([{
                "role": "assistant",
                "content": PROMPT
            }], self.model, stream):
                summary_result += chunk
            
            with open(f"static/conversation_summary/{history_file_name}_summary", encoding="utf-8", mode="w") as f:
                f.write(summary_result)
            

    def select_memory(self, user_id):
        # 获取对话模式
        result = redis_client.get(REDIS_AI_CHAT_NEW_DIALOGUE + str(user_id))

        # 使用旧会话
        if result and result == '0':
            # 获取当前选择的对话文件名
            selected_file = redis_client.get(REDIS_AI_CHAT_DIALOGUE_NAME + str(user_id))
            if selected_file and selected_file.endswith('.json'):  # 确保文件名有效
                # 更新对话名称为选择的文件
                redis_client.set(REDIS_AI_CHAT_DIALOGUE_NAME + str(user_id), selected_file)

            self.load_memory_file(user_id)  # 选择记忆文件
            if self.memory:
                self.history_file = self.memory_file  # 使用记忆文件作为历史文件
        else:
            print("未使用记忆功能。")

    def load_memory_file(self, user_id: str):
        """加载记忆文件"""
        history_dir = "./static/history"   # 获取 history 目录
        try:
            # 获取指定的会话名称
            file_name = redis_client.get(REDIS_AI_CHAT_DIALOGUE_NAME + str(user_id))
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

    def create_history_file(self, phone, user_id) -> str:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        history_dir = './static/history'
        if not os.path.exists(history_dir):
            os.makedirs(history_dir)

        file_name = f"{phone}_{timestamp}.json"

        # 使用旧会话，只不过旧会话是空的
        redis_client.set(REDIS_AI_CHAT_DIALOGUE_NAME + str(user_id), file_name)
        redis_client.set(REDIS_AI_CHAT_NEW_DIALOGUE + str(user_id), 0)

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
            
        return file_name

    def update_history_file(self):
        if not self.history_file:
            # print("警告：没有历史文件路径")
            return

        try:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.messages, f, ensure_ascii=False, indent=4)
            print(f"成功更新历史记录文件: {self.history_file}")
        except Exception as e:
            print(f"更新历史记录文件失败: {str(e)}")

    def select_model(self, type: str):
        """选择模型"""

        self.model = MODEL_DETAILS.get(type, "gpt-4o-mini-2024-07-18")
        if type not in MODEL_DETAILS:
            print("无效的选择，默认使用 gpt-4o-mini-2024-07-18")

    def create_chat_messages(self, prompt, user_msg):

        characteristics = {
            "role": "assistant",
            "personality": "friendly",
            "knowledge_base": "general",
            "preferences": "helpful"
        }
        self.messages = [
            {"role": "system", "content": prompt},
        ]
        return self.messages

    def record_tokens(self, user_id: str, tokens: int):
        # 获取用户使用的语言模型
        language_model = redis_client.get(REDIS_AI_CHAT_SELECTED_TYPE + str(user_id))
        print("language_model:" + str(language_model))
        # 默认设置语言模型

        language_model = MODEL_MAP.get(str(language_model), 'gpt_4o_mini')
        print(f"Using model: {language_model}")


        # 获取之前记录的 token 消耗情况
        result = redis_client.get(REDIS_AI_CHAT_TOKEN_CONSUMPTION + language_model + ":" + str(user_id))

        # 如果没有记录过，直接设置
        if not result:
            redis_client.set(REDIS_AI_CHAT_TOKEN_CONSUMPTION + language_model + ":" + str(user_id), tokens)
        else:
            # 如果记录过，确保 result 可以转换为整数
            try:
                result = int(result)  # 转换为整数
                redis_client.set(REDIS_AI_CHAT_TOKEN_CONSUMPTION + language_model + ":" + str(user_id), result + tokens)
            except (TypeError, ValueError) as e:
                # 如果 result 无法转换为整数（可能是非法数据），可以在这里记录日志或采取其他处理
                logging.error(f"Failed to convert result to integer: {e}")
                # 这里可以选择抛出异常或将 result 重置为 0
                redis_client.set(REDIS_AI_CHAT_TOKEN_CONSUMPTION + language_model + ":" + str(user_id), tokens)


async def Send(type : str, message : str, prompt: str, phone : str, user_id : str, stream: bool = False) -> Union[str, Generator[str, None, None]]:
    # 根据模型类型选择聊天类型
    chat_type = "3"  # 默认为Claude
    if type in ["1", "2", "3", "4"]:  # 4o-mini, 3.5-turbo, gpt-4o, gpt-4-turbo
        chat_type = "1"  # OpenAI
    elif type == "5":  # claude_3_5
        chat_type = "3"  # Claude

    if chat_type == "1":
        strategy_type = "OpenAIChat"
    elif chat_type == "2":
        strategy_type = "ZhipuChat"
    elif chat_type == "3":
        strategy_type = "ClaudeChat"

    config = {
        "openai": {"enable": chat_type == "1"},
        "zhipu": {"enable": chat_type == "2"},
        "anthropic": {"enable": chat_type == "3"}
    }

    selector = ChatStrategySelector(config)
    chat_strategy = selector.select_strategy(strategy_type)
    pipeline = Pipeline(chat_strategy)


    async for chunk in pipeline.run(type, message, prompt, phone, user_id, stream):
        yield chunk