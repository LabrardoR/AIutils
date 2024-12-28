#-*- coding:utf-8 -*-
from typing import List
from . import ChatStrategy

class ChatStrategySelector:
    def __init__(self, config: dict) -> None:
        self.enabled_strategies: List[ChatStrategy] = []
        if config.get("openai", {}).get("enable", False):
            from .openai_chat import OpenAIChat
            self.enabled_strategies.append(OpenAIChat())
        if config.get("zhipu", {}).get("enable", False):
            from .zhipu_chat import ZhipuChat
            self.enabled_strategies.append(ZhipuChat())
        if config.get("anthropic", {}).get("enable", False):
            from .anthropic_chat import ClaudeChat
            self.enabled_strategies.append(ClaudeChat())

    def select_strategy(self, strategy_type: str) -> ChatStrategy:
        available_strategies = [strategy.__class__.__name__ for strategy in self.enabled_strategies]
        print(f"Available strategies: {available_strategies}")  # 添加调试信息
        for strategy in self.enabled_strategies:
            if strategy.__class__.__name__ == strategy_type:
                return strategy
        raise ValueError("Invalid strategy type")