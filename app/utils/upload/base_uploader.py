from abc import ABC, abstractmethod

class BaseUploader(ABC):
    def __init__(self):
        self.api_key = "sk-X8bjNEfwWnxUTK5SE05dA81eC12e45Cc80D09171E687677e"
        self.api_url = "https://aihubmix.com/v1/chat/completions"

    @abstractmethod
    async def analyze_content(self, file_path: str) -> str:
        pass
