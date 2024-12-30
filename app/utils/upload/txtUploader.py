import os
import requests
from .base_uploader import BaseUploader

class TXTUploader(BaseUploader):
    async def analyze_content(self, file_path: str) -> str:
        try:
            # 读取TXT文件
            with open(file_path, 'r', encoding='utf-8') as file:
                text_content = file.read()
            
            headers = {
                "Content-Type": "application/json",
                "Authorization": self.api_key
            }
            
            payload = {
                "model": "gpt-4o-mini",
                "messages": [
                    {
                        "role": "user",
                        "content": f"请对以下文本内容进行分析总结：\n\n{text_content[:3000]}"
                    }
                ],
                "max_tokens": 500
            }
            
            response = requests.post(self.api_url, headers=headers, json=payload)
            response.raise_for_status()
            summary = response.json().get("choices", [{}])[0].get("message", {}).get("content", "无法生成总结")
            
            return summary
            
        except Exception as e:
            print(f"TXT处理错误: {str(e)}")
            return f"TXT处理失败: {str(e)}"
