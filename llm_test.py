#-*- coding:utf-8 -*-
from app.llm.openai_chat import OpenAIChat
from app.llm.zhipu_chat import ZhipuChat
from app.llm import ChatStrategy
from app.llm.strategy import ChatStrategySelector
from queue import Queue
from threading import Thread
import os
import json
import pygame

class Pipeline:
    def __init__(self, chat_strategy: ChatStrategy):
        self.chat_strategy = chat_strategy

    def run(self):
        while True:
            my_msg = input("我：")
            messages = self.create_chat_messages(my_msg)
            AI_msg = self.chat_strategy.chat(messages)
            print("AI：", AI_msg)

    def create_chat_messages(self, user_msg):
        prompt = "Your prompt here" 
        characteristics = {
            "role": "assistant",
            "personality": "friendly",
            "knowledge_base": "general",
            "preferences": "helpful"
        }

        messages = [
            {"role": "system", "content": prompt},
            {"role": "system", "content": json.dumps(characteristics)},
            {"role": "user", "content": user_msg}
        ]
        return messages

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