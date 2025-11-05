from langchain.agents import AgentType
from langchain_community.agent_toolkits import SQLDatabaseToolkit, create_sql_agent
from langchain_community.utilities import SQLDatabase

from core.llm import get_default_llm

# 设置open api密钥
llm = get_default_llm()

# 连接数据库
db = SQLDatabase.from_uri(
    f"",
    # include_tables=["account","account_file","storage"],
    custom_table_info={"account":"查询账号相关的表","account_file":"查询文件夹和文件内容相关的表",
                       "storage":"查询存储相关就查询这张表"})



# 初始化工具包
toolkit = SQLDatabaseToolkit(db=db, llm=llm)
print(f"包含的工具个数:{len(toolkit.get_tools())}")
print("工具列表",[tool.name for tool in toolkit.get_tools()])


# 创建sqlagent
agent = create_sql_agent(llm=llm,
                         toolkit=toolkit,
                         verbose=True,
                         agent_type=AgentType.ZERO_SHOT_REACT_DESCRIPTION,
                         max_iterations=10,
                         max_execution_time=60,
                         return_intermediate_steps=True,
                         max_retries=3,
                         handle_parsing_errors=True,
                         prefix="""
                             你是一个数据库查询助手，请根据用户输入的SQL查询语句，返回查询结果。
                             请使用SQL查询语句，并""",
                         format_instructions="""""",
                         suffix = """"""
                         )

def ask_question(question:str)->str:
    print(f"问题:{question}")
    result = agent.invoke({"input":question})
    return result['output']

# questions = ["数据库有多少张表?","有多少个账号"]
questions = ["hideonboss的手机号是多少?"]
for question in questions:
    print(f"答案:{ask_question(question)}")
    print("-"*50)