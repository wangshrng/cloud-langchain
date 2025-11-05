from fastapi import APIRouter, Depends
from starlette.responses import StreamingResponse
from agents.chat_agent import generate_stream_response
from core.auth import get_current_user
from models.chat_schemas import ChatRequest
from services.chat_service import ChatService
import logging

log = logging.getLogger(__name__)

route = APIRouter(
    prefix="/api/chat",
    tags=["AI聊天助手"],
)

@route.post("/stream")
async def chat_stream(request: ChatRequest, chat_service: ChatService = Depends(ChatService),
                      current_user: dict[str, None] = Depends(get_current_user)):
    account_id = current_user['account_id']
    log.info(f"用户:{account_id}开始对话")
    return StreamingResponse(generate_stream_response(chat_service, account_id, request.message)
    , media_type="text/event-stream")
