#-*- coding:utf-8 -*-
from openai import OpenAI
import json
from . import ChatStrategy

class OpenAIChat(ChatStrategy):
    def __init__(self):
        with open('app/llm/api.json', 'r') as f:
            api_data = json.load(f)
            self.api_key = api_data['api']

        self.client = OpenAI(api_key=self.api_key, base_url="https://aihubmix.com/v1")

    def chat(self, messages, model):
        response = self.client.chat.completions.create(
            model=model,  # 使用传递的模型参数
            messages=messages
        )
        tokens = response.usage.total_tokens
        return response.choices[0].message.content.strip(), tokens  # 返回 tokens
