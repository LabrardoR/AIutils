from typing import Optional

from pydantic import BaseModel, EmailStr, UUID4


class StartChatRequest(BaseModel):
    type : Optional[str] = None # 语言类型
    select_memory: Optional[int] = 0 # 是否启动记忆功能，0默认不启动，1默认启动
    file_number: Optional[int] = 0 # 文件编号，如果上面没填，则下面也不需要填写

class SendMessageRequest(BaseModel):
    message: Optional[str] = None #发送的文字信息
    stream: Optional[bool] = False # 是否流式，False默认非流式，True默认流式
    prompt_type: Optional[str] = None # 提示词
class NewDialogueRequest(BaseModel):
    select: int
    file_name: Optional[str] = None