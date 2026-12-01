from pathlib import Path

from dotenv import load_dotenv
from langchain_community.utilities import SQLDatabase
from langchain_core.prompts import ChatPromptTemplate
from langchain_deepseek import ChatDeepSeek
from pydantic import BaseModel, Field


# 1. 定义模型输出结构
class TableSelection(BaseModel):
    """描述 SQL 查询需要使用的数据表."""

    tables: list[str] = Field(
        description=(
            "完成用户查询所需要的数据库表名称."
            "必须从提供的可用表名中选择."
        )
    )

    reason: str = Field(
        description="解释为什么需要选择这些数据表."
    )

# 2.1 加载环境变量
PROJECT_ROOT = Path(__file__).resolve().parents[1]

# 2.2 连接数据库
db_path= PROJECT_ROOT / "data" / "chinook.db"
db = SQLDatabase.from_uri(
    f"sqlite:///{db_path.as_posix()}"
)

# 2.3  获取真实存在的数据库表
available_tables = set(db.get_usable_table_names())

# 2.4 定义表名验证函数
def validate_tables(selected_tables: list[str]) -> list[str]:

    valid_tables = [
        table
        for table in selected_tables
        if table in available_tables
    ]

    if not valid_tables:
        raise ValueError("模型没有选择有效的数据表")

    return valid_tables



#TODO 这里为什么不直接使用dotenv() 加载环境变量
load_dotenv(PROJECT_ROOT / ".env")

# # 3. 初始化 DeepSeek
# llm = ChatDeepSeek(
#     model = "deepseek-flash",
#     temperature=0,
#     extra_body={
#         "thinking":{
#             "type": "disabled"
#         }
#     }
# )


# ==========================================
# 3. Initialize DeepSeek LLM
# ==========================================

# ** normal parameters: model, temperature, max_tokens,
#                       api_key, api_base, timeout, max_tries,
#                       streaming, extra_body
# llm = ChatDeepSeek(
#     # Model name: specify the DeepSeek model
#     model="deepseek-chat",
#
#     # Temperature: control randomness
#     # 0 means more deterministic output,
#     # suitable for SQL generation
#     temperature=0,
#
#     # Extra API parameters:
#     # Pass DeepSeek-specific parameters that are
#     # not directly configured by standard arguments.
#     extra_body={
#
#         # Thinking Mode configuration
#         "thinking": {
#
#             # disabled: turn off Thinking Mode.
#             # Reason:
#             # Our current Structured Output uses
#             # function_calling, which requires a
#             # compatible tool_choice configuration.
#             # DeepSeek does not support required or
#             # named tool_choice in Thinking Mode.
#             "type": "disabled"
#         }
#     }
# )

llm = ChatDeepSeek(
    # 1. Model configuration
    model="deepseek-chat",

    # 2. Generation configuration
    # Low randomness for more stable SQL generation
    temperature=0,

    # 3. Request configuration
    timeout=60,
    max_retries=2,

    # 4. DeepSeek-specific API configuration
    extra_body={
        "thinking": {
            # Disable thinking mode for compatibility
            # with our current forced structured output
            "type": "disabled"
        }
    }
)


# 4. 创建结构化输出模型
structured_llm = llm.with_structured_output(
    TableSelection,
    # TODO 这里funciton_calling是什么意思, 其次还有别的规划模型结构的方法吗,
    # TODO 可以使用dump_json嘛或者其他方法吗
    method="function_calling"
)

# 5. 创建 Prompt
prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        你是一名数据库结构分析专家。

        你的任务是根据用户的问题，
        判断需要使用哪些数据库表。

        规则：
        1. 只能从提供的表名中选择。
        2. 不要虚构数据库表。
        3. 如果需要关联多个表，可以选择多个表。
        4. 只选择完成查询所必需的表。
        5. 如果问题无法通过现有表回答，
           不要随意选择无关表。

        可用数据库表：
        {table_names}
        """
    ),
    (
        "human",
        "{question}"
    )
])

# 6. 构建  Chain
selector_chain = prompt | structured_llm

# 7. 测试用户问题
question = input("请输入数据库查询需求: ")

result = selector_chain.invoke({
    "table_names":[
        # TODO 这里为什么不包含sqlite_master这张表格
        "Album",
        "Artist",
        "Customer",
        "Employee",
        "Genre",
        "Invoice",
        "InvoiceLine",
        "MediaType",
        "Playlist",
        "PlaylistTrack",
        "Track"
    ],
    "question": question
})

# 2.5 获取并验证 Schema
selected_tables = validate_tables(result.tables)
schema = db.get_table_info(selected_tables)

# 8. 输出结果

print("\n选择的数据表: ")
# TODO 这里怎么知道result里面有tables 这个属性
print(result.tables)

print("\n对应的数据库 Schema：")
print(schema)


# print("\n选择的数据表: ")
# # TODO 这里怎么知道result里面有tables 这个属性
# print(result.tables)

# print("\n选择理由: ")
# print(result.reason)

