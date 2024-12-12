#-*- coding:utf-8 -*-
from openai import OpenAI
import json
from . import ChatStrategy

class OpenAIChat(ChatStrategy):
    def __init__(self):
        with open('./api.json', 'r') as f:
            api_data = json.load(f)
            self.api_key = api_data['api']

        self.client = OpenAI(api_key=self.api_key, base_url="https://aihubmix.com/v1")

    def chat(self, messages):
        response = self.client.chat.completions.create(
            model="gpt-4o-mini-2024-07-18",
            messages=messages
        )
        return response.choices[0].message.content.strip()
