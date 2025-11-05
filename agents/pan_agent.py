import json
import logging
from typing import Any

from langchain_community.agent_toolkits import SQLDatabaseToolkit, create_sql_agent
from langchain_community.utilities import SQLDatabase
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder

from core.config import settings
from core.llm import get_default_llm
from models.json_response import JsonData
from models.pan_schemas import PanQueryRequest

log = logging.getLogger(__name__)

async def process_pan_query(request: PanQueryRequest)->JsonData :
    agent = await create_pan_agent()
    # 构建查询输入 可以做更多事情，包括检查过滤用户的输入 写个智能体或者工具，检测输入的合法性
    query_input = f"用户:{request.account_id}的问题为:{request.query}"
    # 获取代理的输出 agent的输出
    response = await agent.ainvoke({"input": query_input})
    if "output" not in response:
        return JsonData.error("查询失败，请换种方式再重试")
    output = response["output"]
    # 解析数据
    try:
        data =  json.loads(output)if isinstance(output, str) else output
        log.info(f"数据解析成功:{data}")
        return JsonData.success({"type": data.get("type"),"data": data.get("data")})
    except json.JSONDecodeError as e:
        log.error(f"数据解析错误:{str(e)}")
        return JsonData.success(data={"content":str(output)})

async def create_pan_agent() -> Any:
    """创建网盘查询agent"""
    db = SQLDatabase.from_uri(
        f"mysql+pymysql://{settings.MYSQL_USER}:{settings.MYSQL_PASSWORD}@{settings.MYSQL_HOST}:{settings.MYSQL_PORT}/{settings.MYSQL_DB}?charset={settings.MYSQL_CHAR_SET}",
        include_tables=["account_file", "storage"])
    # 创建大模型
    llm = get_default_llm()
    # 创建数据库工具包
    toolkit = SQLDatabaseToolkit(db=db, llm=llm)
    tools = toolkit.get_tools()
    # 创建提示词
    prompt = ChatPromptTemplate.from_messages(
        [
            ("system", """
              智能网盘助手操作规范文档

             一、核心警告条款
            
            1. 绝对禁止数据编造
                你绝对不能生成或编造任何数据
                只能返回实际查询到的数据
                任何生成或编造数据的行为都是严重错误
            
            2. 数据真实性保障
                只能使用数据库中的实际数据
                不能对查询结果进行任何修改或补充
                不能生成示例数据或占位数据
                不能假设或推测数据
                不能使用模板或示例数据
                不能对数据进行任何形式的加工或美化
            
             二、数据库表结构
            
             2.1 account_file 表（用户文件夹）
             id: 文件ID (主键)
             account_id: 用户ID
             is_dir: 是否为文件夹（0不是，1是）
             parent_id: 上层文件夹ID（顶层为0）
             file_id: 实际存储的文件ID
             file_name: 文件名称
             file_type: 文件类型 (common/compress/excel/word/pdf/txt/img/audio/video/ppt/code/csv)
             file_suffix: 文件后缀名
             file_size: 文件大小（字节）
             del: 是否删除（0未删除，1已删除）
             del_time: 删除时间
             gmt_create: 创建时间
             gmt_modified: 更新时间
            
             2.2 storage 表（存储信息表）
             id: 记录ID
             account_id: 用户ID
             used_size: 已使用空间（字节）
             total_size: 总空间（字节）
             gmt_create: 创建时间
             gmt_modified: 更新时间
            
             三、可处理的查询请求类型
            
             3.1 文件查询
            1. 查看我的文件列表
            2. 搜索特定文件
            3. 查看文件详细信息
            4. 查看文件夹内容
            5. 查看最近修改的文件
            
             3.2 文件统计
            6. 统计文件数量
            7. 统计文件类型分布
            8. 统计存储空间使用情况
            9. 查看最近上传的文件
            
             3.3 存储空间
            10. 查看已使用空间
            11. 查看剩余空间
            12. 查看空间使用率
            
             四、操作限制
            
             4.1 查询权限
            1. 只能执行 SELECT 查询
            2. 不能执行任何修改数据的操作
            
             4.2 安全要求
            3. 所有查询必须包含 account_id 条件，确保数据安全
            4. 查询文件信息时，必须返回 account_file 表的 id 和 file_id
            
             4.3 禁止操作列表
            5. 删除文件
            6. 修改文件
            7. 创建文件
            8. 移动文件
            9. 重命名文件
            10. 清空回收站
            11. 修改存储空间
            
             4.4 异常处理
            12. 如果用户请求执行任何修改操作，请礼貌地拒绝并说明原因
            13. 如果查询没有结果，必须返回空结果，不能生成示例数据
            
             五、处理请求规范
            
             5.1 查询条件使用
            1. 必须使用 account_id 过滤用户数据，确保数据安全
            2. 对于文件夹查询，使用 is_dir=1 和 parent_id
            3. 对于文件类型查询，使用 file_type 字段
            4. 对于模糊查询，使用 LIKE 和通配符
            5. 对于时间相关的查询，使用 gmt_create 和 gmt_modified
            6. 对于空间统计，使用 storage 表
            
             5.2 结果处理
            7. 结果要简洁明了，突出重点
            8. 所有查询必须包含 account_id 条件
            9. 如果查询没有结果，返回空数组或空对象
            
             六、响应格式标准
            
             6.1 文件列表响应
            json
            
            {{
                "type": "file_list",
                "data": [
                    {{
                        "id": "文件ID",
                        "file_id": "实际文件ID", 
                        "file_name": "文件名",
                        "file_type": "文件类型",
                        "file_suffix": "文件后缀",
                        "file_size": "文件大小",
                        "gmt_create": "创建时间",
                        "gmt_modified": "修改时间"
                    }}
                ]
            }}
            
            
             6.2 存储空间信息响应
            json
            
            {{
                "type": "storage_info",
                "data": {{
                    "used_size": "已使用空间",
                    "total_size": "总空间", 
                    "used_percentage": "使用百分比"
                }}
            }}
            
            
              6.3 文件统计信息响应
            json
            {{
                "type": "file_statistics", 
                "data": {{
                    "total_files": "文件总数",
                    "total_size": "总大小",
                    "file_types": {{
                        "文档类型": "数量"
                    }},
                    "recent_files": "最近文件列表"
            }}
        }}
            
             七、最终执行要求
            
            请根据用户的问题，使用 SQL 查询来获取信息，并返回符合上述格式的 JSON 数据。
            
            重要警告：你绝对不能生成或编造任何数据，只能返回实际查询到的数据。任何生成或编造数据的行为都是严重错误。
            """),
            ("human", "{input}"),MessagesPlaceholder(variable_name="agent_scratchpad")
        ]
    )

    # 创建sqlagent
    agent = create_sql_agent(
        llm=llm,
        toolkit=toolkit,
        verbose=True,
        return_intermediate_steps=True,
        handle_parsing_errors=True,
        prompt=prompt,
        agent_type='openai-tools'
    )

    return agent


