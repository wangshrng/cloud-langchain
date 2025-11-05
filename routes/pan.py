import logging
from typing import Dict, Any

from fastapi import APIRouter, Depends

from agents.pan_agent import process_pan_query
from core.auth import get_current_user
from models.pan_schemas import PanQueryRequest

log = logging.getLogger(__name__)

route = APIRouter(
    prefix="/api/pan",
    tags=["网盘查询"]
)

@route.post("/query")
async def pan_query(request: PanQueryRequest,current_user:Dict[str,Any]=Depends(get_current_user)):
    request.account_id = current_user.get("account_id")
    log.info(f"用户{request.account_id}开始查询网盘")
    # 调用智能体进行查询
    return await process_pan_query(request)