from contextlib import asynccontextmanager

from fastapi import FastAPI
from tortoise.contrib.fastapi import register_tortoise

from app.api.AI import api_ai
from fastapi.middleware.cors import CORSMiddleware
from app.api.purchase import api_pay
from app.api.user import api_user
from fastapi import FastAPI, WebSocket, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from app.llm.strategy import ChatStrategySelector
from app.llm.openai_chat import OpenAIChat
import json
import asyncio
from app.api.api_test import api_test
# web 服务器
import uvicorn


from app.config.db_config import mysql_config


app = FastAPI()
app.include_router(api_user, prefix="/user", tags=["用户接口", ])

app.include_router(api_pay, prefix="/pay", tags=["支付相关接口"])


app.include_router(api_ai, prefix="/ai", tags=["AI相关接口"])


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # 允许所有来源
    allow_credentials=True,
    allow_methods=["*"],  # 允许所有方法
    allow_headers=["*"],  # 允许所有头
)

# app.include_router(api_test, prefix="/test", tags=["测试接口，后期会删除",])
# 初始化 Tortoise ORM
register_tortoise(
    app,
    config=mysql_config,
    generate_schemas=False,  # 开发环境可以生成表结构，生产环境建议关闭
    add_exception_handlers=True,  # 显示错误信息
)

@app.get("/hello")
async def root():
    return {"message": "FastAPI启动成功, 这是一个接口！"}


@app.get("/")
async def get():
    with open("app/templates/index.html", "r", encoding='utf-8') as f:
        html_content = f.read()
    return HTMLResponse(content=html_content, status_code=200)


@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    chat_type = await websocket.receive_text()
    if chat_type == "1":
        strategy_type = "OpenAIChat"
    elif chat_type == "2":
        strategy_type = "ZhipuChat"
    else:
        strategy_type = "OpenAIChat"

    config = {
        "openai": {"enable": chat_type == "1"},
        "zhipu": {"enable": chat_type == "2"}
    }

    selector = ChatStrategySelector(config)
    chat_strategy = selector.select_strategy(strategy_type)

    while True:
        data = await websocket.receive_text()
        messages = [{"role": "user", "content": data}]
        response_text, _ = chat_strategy.stream_chat(messages, "gpt-3.5-turbo")
        await websocket.send_text(response_text)


@app.post("/chat")
async def chat(req: Request):
    body = await req.json()
    content = body.get("content", "")

    chat_strategy = OpenAIChat()
    messages = [{"role": "user", "content": content}]

    return StreamingResponse(generate_stream_response(chat_strategy, messages), media_type="text/event-stream")


async def generate_stream_response(chat_strategy, messages):
    """流式响应"""
    response = chat_strategy.client.chat.completions.create(
        model="gpt-3.5-turbo",
        messages=messages,
        stream=True
    )
    for chunk in response:
        content = chunk.choices[0].delta.content
        if content:
            yield f"{content}"


if __name__ == '__main__':
    uvicorn.run("main:app", host="127.0.0.1", port=8000, reload=True)
