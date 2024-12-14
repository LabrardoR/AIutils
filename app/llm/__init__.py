
#-*- coding:utf-8 -*-
from abc import ABC, abstractmethod
from typing import Union, Generator

class ChatStrategy(ABC):
    @abstractmethod
    def chat(self, messages, model, stream: bool = False) -> Union[str, Generator[str, None, None]]:
        pass