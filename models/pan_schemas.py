from datetime import datetime
from typing import Optional, Dict, Any

from pydantic import BaseModel


class PanQueryRequest(BaseModel):
    """网盘查询请求模型"""
    account_id: Optional[int] = None # 从token中获取
    query: str

class FileInfo(BaseModel):
    """文件信息模型"""
    id: int # account_file表的id
    file_id: int # 实际存储的文件id
    file_name: str
    file_size: int
    file_type: str
    file_suffix: str
    gmt_create: datetime
    gmt_modified: datetime

class StorageInfo(BaseModel):
    """存储空间信息模型"""
    used_size: int
    total_size: int
    used_percentage: float

class FileStatistics(BaseModel):
    """文件统计信息模型"""
    total_files: int
    total_size: int
    file_types: dict[str, int]
    recent_files: list[FileInfo]

class PanQueryResponse(BaseModel):
    """网盘查询响应模型"""
    type: str
    data: Dict[str,Any]