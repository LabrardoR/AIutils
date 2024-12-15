#-*- coding:utf-8 -*-
from openai import AsyncOpenAI
import json
from . import ChatStrategy
from typing import Union, Generator
import tiktoken

class OpenAIChat(ChatStrategy):
    def __init__(self):
        with open('app/llm/api.json', 'r') as f:
            api_data = json.load(f)
            self.api_key = api_data['api']

        self.client = AsyncOpenAI(api_key=self.api_key, base_url="https://aihubmix.com/v1")

    async def chat(self, messages, model, stream: bool = False) -> Union[str, Generator[str, None, None]]:
        '''
        Args:
            messages: 消息列表
            model: 语言模型
            stream: 是否流式，False默认非流式，True默认流式
        '''
        if stream:
            response = await self.client.chat.completions.create(
                model=model,  # 使用传递的模型参数
                messages=messages,
                stream=True
            )
            response_text = ""
            async for chunk in response:
                if chunk.choices[0].delta is not None:
                    delta = chunk.choices[0].delta.content 
                    if delta is not None:
                        yield delta, 0
                        response_text += delta
            enc = tiktoken.encoding_for_model(model)
            tokens = len(enc.encode(response_text))
            yield "", tokens

        else:
            response = await self.client.chat.completions.create(
                model=model,  # 使用传递的模型参数
                messages=messages,
                stream=False
            )
            tokens = response.usage.total_tokens
            yield response.choices[0].message.content.strip(), tokens