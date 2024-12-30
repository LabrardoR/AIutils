import os
import base64
import requests
from .base_uploader import BaseUploader

class PictureUploader(BaseUploader):
    def encode_image(self, image_path: str) -> str:
        with open(image_path, mode="rb") as image_file:
            return base64.b64encode(image_file.read()).decode('utf-8')

    async def analyze_content(self, image_path: str) -> str:
        base64_image = self.encode_image(image_path)
        
        headers = {
            "Content-Type": "application/json",
            "Authorization": self.api_key
        }
        
        payload = {
            "model": "gpt-4o-mini",
            "messages": [
                {
                    "role": "user",
                    "content": [
                        {
                            "type": "text",
                            "text": "请描述这张图片,尽量完善下，详；具体内容包括所有文字与图片中空间描述"
                        },
                        {
                            "type": "image_url",
                            "image_url": {
                                "url": f"data:image/jpeg;base64,{base64_image}",
                                "detail": "low"
                            }
                        }
                    ]
                }
            ],
            "max_tokens": 300
        }
        
        try:
            response = requests.post(self.api_url, headers=headers, json=payload)
            response.raise_for_status()
            description = response.json().get("choices", [{}])[0].get("message", {}).get("content", "无描述")
            return description
        except Exception as e:
            print(f"图片分析出错: {str(e)}")
            return "图片分析失败"
