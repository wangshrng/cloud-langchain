# 统一响应
from typing import Optional, Any, Literal

from pydantic import BaseModel


class JsonData(BaseModel):
    """ 通用数据响应格式 """
    code: int = 0
    msg: Optional[str] = None
    data: Optional[Any] = None
    type: Literal ["stream","text"] = "stream"

    # 成功
    @classmethod
    def success(cls,data:Any) -> "JsonData":
        """ 成功响应 """
        return cls(code=0,data=data,type="text")

    # 失败
    @classmethod
    def error(cls,msg:str="error",code:int=-1) -> "JsonData":
        """ 失败响应 """
        return cls(code=code,msg=msg,type="text")

    @classmethod
    def stream_data(cls,data:Any,meg: str="")-> "JsonData":
        """ 流式响应 """
        return cls(code=0,data=data,msg=meg,type="stream")