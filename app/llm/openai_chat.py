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

    def stream_chat(self, messages, model):
        response = self.client.chat.completions.create(
            model=model,  # 使用传递的模型参数
            messages=messages,
            stream=True  # 启用流式响应
        )
        
        response_text = ""
        for chunk in response:
            content = chunk.choices[0].delta.content
            if content:
                print(content, end='')  # 逐块打印内容
                response_text += content  # 累加响应文本

        # 使用 tiktoken 计算 tokens
        import tiktoken
        enc = tiktoken.encoding_for_model(model)
        tokens = len(enc.encode(response_text))
        return response_text.strip(), tokens  # 返回 tokens
