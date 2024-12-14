from fastapi import FastAPI, WebSocket, Request
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from app.llm.strategy import ChatStrategySelector
from app.llm.openai_chat import OpenAIChat
import json
import asyncio

app = FastAPI()

# 允许跨域请求
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
async def get():
    with open("app/templates/index.html", "r") as f:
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
