#-*- coding:utf-8 -*-
from app.llm import ChatStrategy
from app.llm.strategy import ChatStrategySelector
import json
import os
import datetime

class Pipeline:
    def __init__(self, chat_strategy: ChatStrategy):
        self.chat_strategy = chat_strategy
        self.messages = []
        self.model = None  # 添加模型属性
        self.history_file = None  # 添加历史文件属性
        self.memory = []  # 添加记忆属性

    def run(self):
        self.select_memory()  # 第一次运行时选择记忆
        if not self.memory:
            self.create_history_file()  # 如果没有选择记忆文件，则创建新的历史文件
        while True:
            self.select_model()  # 每次运行时选择模型
            output_mode = self.select_output_mode()  # 选择输出方式
            my_msg = input("我：")
            self.messages.append({"role": "user", "content": my_msg})
            if output_mode == "1":
                AI_msg, tokens = self.chat_strategy.chat(self.messages, self.model)  # 传递模型参数并接收 tokens
            else:
                AI_msg, tokens = self.chat_strategy.stream_chat(self.messages, self.model)  # 使用流式输出
            print("\nAI：", AI_msg)
            self.messages.append({"role": "assistant", "content": AI_msg})
            self.record_tokens(tokens)  # 记录 tokens
            self.update_history_file()  # 更新历史文件

    def select_output_mode(self):
        output_mode = input("选择输出方式 (1: 普通输出, 2: 流式输出): ")
        if output_mode not in ["1", "2"]:
            print("无效的选择，默认使用普通输出")
            output_mode = "1"
        return output_mode

    def select_memory(self):
        use_memory = input("是否使用记忆功能 (y/n): ")
        if use_memory.lower() == 'y':
            self.load_memory_file()  # 选择记忆文件
            if self.memory:
                self.messages = self.memory  # 使用记忆文件中的内容
                self.history_file = self.memory_file  # 使用记忆文件作为历史文件
                print("记忆已加载。")
            else:
                print("没有可用的记忆文件。")
        else:
            print("未使用记忆功能。")

    def load_memory_file(self):
        history_dir = './history'
        files = [f for f in os.listdir(history_dir) if os.path.isfile(os.path.join(history_dir, f))]
        if not files:
            print("没有可用的记忆文件。")
            return

        print("可用的记忆文件：")
        for i, file in enumerate(files):
            print(f"{i + 1}: {file}")

        file_index = int(input("选择记忆文件编号: ")) - 1
        if 0 <= file_index < len(files):
            self.memory_file = os.path.join(history_dir, files[file_index])
            with open(self.memory_file, 'r', encoding='utf-8') as f:
                self.memory = json.load(f)
            print(f"已加载记忆文件: {files[file_index]}")
        else:
            print("无效的选择，未加载记忆文件。")

    def create_history_file(self):
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        history_dir = './history'
        if not os.path.exists(history_dir):
            os.makedirs(history_dir)
        self.history_file = os.path.join(history_dir, f"chat_{timestamp}.json")
        with open(self.history_file, 'w', encoding='utf-8') as f:
            json.dump(self.messages, f, ensure_ascii=False, indent=4)

    def update_history_file(self):
        if self.history_file:
            with open(self.history_file, 'w', encoding='utf-8') as f:
                json.dump(self.messages, f, ensure_ascii=False, indent=4)

    def select_model(self):
        self.model = input("选择模型 (1: gpt-4o-mini-2024-07-18, 2: gpt-3.5-turbo): ")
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

if __name__ == "__main__":
    chat_type = input("选择聊天类型 (1: OpenAI, 2: Zhipu): ")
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
    pipeline.run()