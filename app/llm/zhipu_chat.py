#-*- coding:utf-8 -*-
from zhipuai import ZhipuAI
import json
from . import ChatStrategy

class ZhipuChat(ChatStrategy):
    def __init__(self):
        with open('app/llm/api.json', 'r') as f:
            api_data = json.load(f)
            self.api_key = api_data['zhipu_api']

        self.client = ZhipuAI(api_key=self.api_key)

    def chat(self, messages):
        response = self.client.chat.completions.create(
            model="glm-4",
            messages=messages
        )
        return response.choices[0].message.content