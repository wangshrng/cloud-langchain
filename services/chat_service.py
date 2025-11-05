import datetime
import logging
from typing import List, Dict

import redis
import json

from core.config import settings
from core.llm import get_default_llm

logger = logging.getLogger(__name__)


class ChatService:
    def __init__(self):
        self.llm = get_default_llm()
        self.redis_client = redis.Redis(
            host=settings.REDIS_HOST,
            port=settings.REDIS_PORT,
            db=settings.REDIS_DB,
            max_connections=settings.REDIS_MAX_CONNECTIONS,
            decode_responses=True
        )

    def _get_chat_key(self, account_id: str) -> str:
        """ 获取用户会话历史key """
        return f"chat_history:{account_id}"

    def save_chat_hisroty(self, account_id: str, message: List[Dict]):
        """ 保存用户会话历史 """
        # 获取key
        key = self._get_chat_key(account_id)
        self.redis_client.set(key, json.dumps(message))

    def get_chat_hisroty(self, account_id: str) -> List[Dict]:
        """ 获取用户会话历史 """
        # 获取key
        key = self._get_chat_key(account_id)
        # 获取数据
        data = self.redis_client.get(key)
        if data:
            return json.loads(data)
        return []

    def add_message(self, account_id: str, role: str, content: str):
        """ 添加一条消息到聊天历史 """
        chat_history = self.get_chat_hisroty(account_id)
        chat_history.append({"role": role, "content": content, "timestamp": datetime.datetime.now().isoformat()})
        # 增加更多逻辑 TODO 基于聊天记录做分析
        self.save_chat_hisroty(account_id, chat_history)

    def clear_chat_hisroty(self, account_id: str):
        """ 清空用户会话历史 """
        key = self._get_chat_key(account_id)
        self.redis_client.delete(key)

    def save_chat_message(self, account_id: str, user_message: str, assistant_message: str):
        """ 保存用户对话消息 """
        self.add_message(account_id, "user", user_message)
        self.add_message(account_id, "assistant", assistant_message)

    async def generate_summary(self, account_id: str) -> str:
        """ 生成摘要 """
        try:
            # 获取最新的聊天记录
            messages = self.get_chat_hisroty(account_id)
            if not messages:
                return ""
            # 构建提示词
            prompt = f""" 请根据以下对话历史生成一个简洁的核心摘要，突出主要话题和关键信息：
                {json.dumps(messages, ensure_ascii=False, indent=2)}
                
                摘要要求:
                    1.突出对话的主要话题和关键信息
                    2.使用第三人称描述，提取重要数据/时间节点/待办事项
                    3.保留原始对话中的重要细节
                    4.确保包含最新的对话内容
                
            """
            # 生成摘要
            response = await self.llm.ainvoke(prompt)
            new_summary = response.content
            # 获取历史摘要
            summary_key = self._get_summary_key(account_id)
            old_summary = self.redis_client.get(summary_key)
            final_summary = ""
            if old_summary:
                # 如果存在旧摘要，则进行合并
                merge_prompt = f""" 请将以下两个摘要合并成一个新的摘要：
                
                旧摘要:
                {old_summary}
                
                新摘要:
                {new_summary}
                
                合并要求:
                    1.保留两个摘要中的重要信息
                    2.突出对话的主要话题和关键信息
                    3.使用第三人称描述，提取重要数据/时间节点/待办事项
                    4.保留原始对话中的重要细节
                    5.确保包含最新的对话内容
                    
                """
                merge_response = await self.llm.ainvoke(merge_prompt)
                final_summary = merge_response.content
            else:
                final_summary = new_summary

            # 更新缓存
            self.redis_client.set(summary_key, final_summary)
            return final_summary
        except Exception as e:
            logger.error(f"生成摘要失败：{e}")
            return "生成摘要失败"

    def _get_summary_key(self, account_id: str) -> str:
        """ 获取用户摘要key """
        return f"chat_summary:{account_id}"
