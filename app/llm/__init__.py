
#-*- coding:utf-8 -*-
from abc import ABC, abstractmethod

class ChatStrategy(ABC):
    @abstractmethod
    def chat(self, messages):
        pass