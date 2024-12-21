#-*- coding:utf-8 -*-
from openai import OpenAI
from app.utils.mindmap.prompt import summary

class Summary:
    def __init__(self):
        self.api_key = "sk-X8bjNEfwWnxUTK5SE05dA81eC12e45Cc80D09171E687677e"

        self.client = OpenAI(api_key=self.api_key, base_url="https://aihubmix.com/v1")

    def chat(self, messages, model):
        response = self.client.chat.completions.create(
            model=model,  # 使用传递的模型参数
            messages=messages
        )
        # tokens = response.usage.total_tokens
        return response.choices[0].message.content.strip()
    #, tokens  # 返回 tokens

    def generate_markdown(self, input_text, model="gpt-4o-mini-2024-07-18"):
        messages = [
            {"role": "system", "content": summary},
            {"role": "user", "content": input_text}
        ]
        response_text, tokens = self.chat(messages, model)
        # print('tokens:', tokens)
        return response_text  # 返回生成的 Markdown


