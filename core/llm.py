from langchain_openai import ChatOpenAI

from core.config import settings


# 获取模型
def get_default_llm():
    return ChatOpenAI(
        api_key=settings.LLM_API_KEY,
        model=settings.LLM_MODEL_NAME,
        base_url=settings.LLM_BASE_URL,
        streaming=settings.LLM_STREAMING,
        temperature=settings.LLM_TEMPERATURE
    )