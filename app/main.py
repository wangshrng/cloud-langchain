# 程序入口
import uvicorn
from fastapi import FastAPI
import logging

from starlette.middleware.cors import CORSMiddleware

from core.config import settings
from core.exceptions import ApiException, api_exception_handler
from routes import chat, doc, pan
import os

os.environ["LANGCHAIN_TRACING_V2"] = "true"  # 改为 true
os.environ["LANGCHAIN_ENDPOINT"] = "https://api.smith.langchain.com"
os.environ["LANGCHAIN_API_KEY"] = ""
os.environ["LANGCHAIN_PROJECT"] = ""

app = FastAPI(
    title=settings.APP_NAME,
    description="AI智能体中心API服务",
    version="0.1.0",
)

# 导入路由
app.include_router(chat.route)
app.include_router(doc.route)
app.include_router(pan.route)

# 日志配置
logging.basicConfig(
    level=logging.INFO,
    filename="../logs/app.log",
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
    encoding = "utf-8"
)
logging.info("启动服务...")
# logging.warning("启动服务...")

# 开启跨域配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 添加异常处理器
app.add_exception_handler(ApiException, api_exception_handler)
# 项目根目录
@app.get("/")
async def root():
    return {
        "message": "欢迎使用AI智能体中心API",
        "version":"1.0.0",
        "available_agents":["chat","doc","pan"] # 列出可用的智能体
    }

# 启动服务器的命令
if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8081)