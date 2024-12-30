import os
import PyPDF2
import requests
from .base_uploader import BaseUploader

class PDFUploader(BaseUploader):
    async def analyze_content(self, file_path: str) -> str:
        try:
            # 读取PDF文件
            text_content = self._extract_text_from_pdf(file_path)
            
            # 使用AI进行处理和总结
            headers = {
                "Content-Type": "application/json",
                "Authorization": self.api_key
            }
            
            payload = {
                "model": "gpt-4o-mini",
                "messages": [
                    {
                        "role": "user",
                        "content": f"请对以下PDF文档内容进行分析总结：\n\n{text_content[:3000]}"  # 限制文本长度
                    }
                ],
                "max_tokens": 500
            }
            
            response = requests.post(self.api_url, headers=headers, json=payload)
            response.raise_for_status()
            summary = response.json().get("choices", [{}])[0].get("message", {}).get("content", "无法生成总结")
            
            return summary
            
        except Exception as e:
            print(f"PDF处理错误: {str(e)}")
            return f"PDF处理失败: {str(e)}"
    
    def _extract_text_from_pdf(self, file_path: str) -> str:
        try:
            with open(file_path, 'rb') as file:
                # 创建PDF阅读器对象
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                
                # 遍历所有页面并提取文本
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"
                
                return text.strip()
                
        except Exception as e:
            print(f"PDF文本提取错误: {str(e)}")
            return ""
