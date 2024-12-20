#-*- coding:utf-8 -*-
from zhipuai import ZhipuAI
import json
from . import ChatStrategy
from app.secret import zhipu_ai_key

class ZhipuChat(ChatStrategy):
    def __init__(self):
        self.api_key = zhipu_ai_key

        self.client = ZhipuAI(api_key=self.api_key)

    def chat(self, messages):
        response = self.client.chat.completions.create(
            model="glm-4",
            messages=messages
        )
        return response.choices[0].message.content