
import json
import os
from datetime import datetime, timedelta
from pathlib import Path
from fastapi.responses import StreamingResponse
from fastapi import APIRouter, HTTPException, Depends, Request
from app.config.constant import REDIS_USER_REGISTER_CODE, REDIS_AI_CHAT_SELECTED_TYPE, REDIS_AI_CHAT_NEW_DIALOGUE, \
    REDIS_AI_CHAT_DIALOGUE_NAME, REDIS_AI_CHAT_TOKEN_CONSUMPTION, ADMIN_ROLE
from app.models.User import User
from app.schemas.AI import StartChatRequest, SendMessageRequest, NewDialogueRequest
from app.utils.redis import get_redis
from app.utils.user import get_current_user, get_code, check_code
from app.utils.llm_use import Send

api_ai = APIRouter()

redis_client = get_redis()