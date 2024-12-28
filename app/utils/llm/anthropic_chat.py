#-*- coding:utf-8 -*-
from openai import AsyncOpenAI
from . import ChatStrategy
from typing import Union, Generator
from app.config.secret import config
import tiktoken

class ClaudeChat(ChatStrategy):
    def __init__(self):
        self.api_key = config.claude_key
        self.client = AsyncOpenAI(api_key=self.api_key, base_url="https://chatapi.zjt66.top/v1")
        # 使用 GPT-4 的分词器来估算token，因为它与Claude的分词方式相似
        self.tokenizer = tiktoken.encoding_for_model("gpt-4")

    def count_tokens(self, text: str) -> int:
        """使用tiktoken估算token数量"""
        return len(self.tokenizer.encode(text))

    async def chat(self, messages, model, stream: bool = False) -> Union[str, Generator[str, None, None]]:
        '''
        Args:
            messages: 消息列表
            model: 语言模型
            stream: 是否流式，False默认非流式，True默认流式
        '''
        if stream:
            response = await self.client.chat.completions.create(
                model=model,
                messages=messages,
                stream=True
            )
            response_text = ""
            async for chunk in response:
                if chunk.choices[0].delta is not None:
                    delta = chunk.choices[0].delta.content 
                    if delta is not None:
                        response_text += delta
                        yield delta, 0
            
            # 使用tiktoken估算token数
            tokens = self.count_tokens(response_text)
            yield "", tokens

        else:
            response = await self.client.chat.completions.create(
                model=model,
                messages=messages,
                stream=False
            )
            response_text = response.choices[0].message.content.strip()
            # 使用tiktoken估算token数
            tokens = self.count_tokens(response_text)
            yield response_text, tokens

# # 测试代码
# async def main():
#     chat = ClaudeChat()
#     messages = [
#         {"role": "system", "content": "你是一个有帮助的助手。"},
#         {"role": "user", "content": "你好，请简单介绍下你自己。"}
#     ]

#     print("\n===流式调用===")
#     full_response = ""
#     async for chunk, tokens in chat.chat(messages, "claude-3-5-sonnet-20241022", stream=True):
#         if chunk:
#             print(chunk, end='', flush=True)
#             full_response += chunk
#         elif tokens > 0:
#             print(f"\n\n完整响应:\n{full_response}")
#             print(f"使用的token数: {tokens}")

# if __name__ == "__main__":
#     import asyncio
#     asyncio.run(main())