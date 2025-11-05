import asyncio

from fastapi import Depends, APIRouter
from starlette.responses import StreamingResponse

from models.doc_schemas import DocumentRequest
from models.json_response import JsonData
from services.doc_service import DocumentService

route = APIRouter(
    prefix="/api/document",
    tags=["AI文档助手"],
)

async def generate_stream_response(request: DocumentRequest, doc_services:DocumentService):
    async for chunk in doc_services.process_document_stream(request):
        response = JsonData.stream_data(chunk)
        yield f"data:{response.model_dump_json()}\n\n"
        await asyncio.sleep(0.01)
    yield "data: [DONE]\n\n"

@route.post("/stream")
async def process_document_stream(request: DocumentRequest, doc_service:DocumentService = Depends(DocumentService)):
    """
     处理文档
    """
    return StreamingResponse(generate_stream_response(request, doc_service), media_type="text/event-stream")