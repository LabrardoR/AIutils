import os
import requests
import markdown
from .base_uploader import BaseUploader

class MDUploader(BaseUploader):
    async def analyze_content(self, file_path: str) -> str:
        try:
            # 读取MD文件
            with open(file_path, 'r', encoding='utf-8') as file:
                md_content = file.read()
            
            # 将Markdown转换为纯文本
            html = markdown.markdown(md_content)
            # 简单移除HTML标签（实际使用可能需要更复杂的处理）
            text_content = html.replace('<p>', '').replace('</p>', '\n')
            
            headers = {
                "Content-Type": "application/json",
                "Authorization": self.api_key
            }
            
            payload = {
                "model": "gpt-4o-mini",
                "messages": [
                    {
                        "role": "user",
                        "content": f"请对以下Markdown文档内容进行分析总结：\n\n{text_content[:3000]}"
                    }
                ],
                "max_tokens": 500
            }
            
            response = requests.post(self.api_url, headers=headers, json=payload)
            response.raise_for_status()
            summary = response.json().get("choices", [{}])[0].get("message", {}).get("content", "无法生成总结")
            
            return summary
            
        except Exception as e:
            print(f"Markdown处理错误: {str(e)}")
            return f"Markdown处理失败: {str(e)}"
