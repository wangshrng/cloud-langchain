# 身份认证
import logging
from typing import Optional
from fastapi.params import Header
import jwt

from core.config import settings
from core.exceptions import ApiException

log = logging.getLogger(__name__)

def remove_prefix(token:str) -> str:
    """ 去除token前缀 """
    return token.replace(settings.JWT_LOGIN_SUBJECT,"").strip() if token.startswith(settings.JWT_LOGIN_SUBJECT) else token

async def get_current_user(token: Optional[str] = Header(None)) -> dict[str, str]:
    """
        获取当前用户信息
       args:
            token：jwt token字符串，从请求头中获取
       returns：
            dict[str,None]:包含用户信息的字典，格式为{"account_id":int,"username":str}
       raises：
            ApiException: 当token无效，过期或者解析失败时抛出异常
    """
    try:
        # 验证token是否存在
        if not token or token.strip() == "":
            raise ApiException(msg="token不能为空",code=-1)

        # 去除token前缀并解析
        token = remove_prefix(token)
        # 验证token内容
        payload = jwt.decode(token,settings.JWT_SECRET,algorithms=[settings.JWT_ALGORITHM])

        # 验证token内容
        if payload.get("sub") != settings.JWT_LOGIN_SUBJECT or not payload.get("accountId"):
            raise ApiException(msg="无效的认证凭据",code=-1)

        # 记录日志并返回用户信息
        log.info(f"pyload:{payload}")
        log.info(f"jwt解析成功,accountId: {payload.get('accountId')},username: {payload.get('username')}")
        return {"account_id":payload.get("accountId"),"username":payload.get("username")}

    except Exception as e:
        log.error(f"jwt处理失败:{str(e)}")
        raise ApiException(msg="无效的认证凭据",code=-1)