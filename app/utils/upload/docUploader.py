import os
import docx
import requests
from .base_uploader import BaseUploader

class DOCUploader(BaseUploader):
    async def analyze_content(self, file_path: str) -> str:
        try:
            # 读取DOC/DOCX文件
            text_content = self._extract_text_from_doc(file_path)
            
            headers = {
                "Content-Type": "application/json",
                "Authorization": self.api_key
            }
            
            payload = {
                "model": "gpt-4o-mini",
                "messages": [
                    {
                        "role": "user",
                        "content": f"请对以下Word文档内容进行分析总结：\n\n{text_content[:3000]}"
                    }
                ],
                "max_tokens": 500
            }
            
            response = requests.post(self.api_url, headers=headers, json=payload)
            response.raise_for_status()
            summary = response.json().get("choices", [{}])[0].get("message", {}).get("content", "无法生成总结")
            
            return summary
            
        except Exception as e:
            print(f"DOC处理错误: {str(e)}")
            return f"DOC处理失败: {str(e)}"
    
    def _extract_text_from_doc(self, file_path: str) -> str:
        try:
            doc = docx.Document(file_path)
            text = []
            for para in doc.paragraphs:
                text.append(para.text)
            return '\n'.join(text)
                
        except Exception as e:
            print(f"DOC文本提取错误: {str(e)}")
            return ""
