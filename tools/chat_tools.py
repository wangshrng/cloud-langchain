# 工具
# 设置search的api密钥
import os
import urllib.parse  # 明确导入 parse 模块
import urllib3
from langchain_community.utilities import SearchApiAPIWrapper
from langchain_core.tools import tool

os.environ["SEARCHAPI_API_KEY"] = ""

# 定义搜索工具
@tool("web_search",return_direct=False)
def web_search(search_query: str) -> str:
    """ 使用此工具搜索最新的互联网信息，当你需要获取实时信息或不确定某个事实时使用 """
    try:
        # 实例化SearchApiWrapper对象，用于调用搜索API
        search = SearchApiAPIWrapper()
        result = search.results(search_query)
        return "\n\n".join([f"来源:{res['title']}\n内容:{res['snippet']}"
                            for res in result['organic_results']])
    except Exception as e:
        return f"搜索失败：{e}"

def get_chat_tools():
    """ 获取工具列表 """
    tools = [
        web_search,
        query_express
    ]
    return tools

# 查询快递单号工具
@tool("query_express",return_direct=False)
def query_express(express_number: str) -> str:
    """ 查询快递单号，当需要查询快递单号时使用 """
    try:
        host = 'https://kzexpress.market.alicloudapi.com'
        path = '/api-mall/api/express/query'
        method = 'POST'
        appcode = ''
        body = {}
        url = host + path
        http = urllib3.PoolManager()
        headers = {
            'Content-Type': 'application/x-www-form-urlencoded; charset=UTF-8',
            'Authorization': 'APPCODE ' + appcode
        }
        body['expressNo'] = express_number
        # body['mobile'] = '''mobile'''
        post_data = urllib.parse.urlencode(body).encode('utf-8')
        response = http.request(method, url, body=post_data, headers=headers)
        content = response.data.decode('utf-8')
        if content:
            print(content)
            return content
        else:
            return "查询无结果"
    except Exception as e:
        return f"查询失败：{e}"
