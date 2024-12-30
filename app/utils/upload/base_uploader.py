from abc import ABC, abstractmethod

class BaseUploader(ABC):
    def __init__(self):
        self.api_key = "sk-v7jHlPPqx8wRftPrDivoBWU6YWmwL7CscN3xQyIeJAORC3T5"
        self.api_url = "https://chatapi.zjt66.top/v1/chat/completions"

    @abstractmethod
    async def analyze_content(self, file_path: str) -> str:
        pass
