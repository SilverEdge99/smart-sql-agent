from pathlib import Path

from dotenv import load_dotenv
from pydantic import BaseModel, Field

from langchain_deepseek import ChatDeepSeek
from langchain_core.prompts import ChatPromptTemplate


# 1. 定义结构化输出
class TableSelection(BaseModel):

    tables: list[str] = Field(
        description="完成查询所需要的数据库表"
    )

    reason: str = Field(
        description="选择这些表的原因"
    )


# 2. 初始化 DeepSeek
PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")

llm = ChatDeepSeek(
    model="deepseek-chat",
    temperature=0,
    timeout=60,
    max_retries=2,
    extra_body={
        "thinking": {
            "type": "disabled"
        }
    }
)


# 3. 创建 Schema Selector Chain
prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        你是一名数据库结构分析专家。

        根据用户问题选择需要的数据表。

        规则：
        1. 只能选择可用表名。
        2. 不允许虚构表名。
        3. 只选择必要的数据表。
        4. 考虑表之间的关联关系。

        可用表名：
        {table_names}
        """
    ),
    ("human", "{question}")
])

selector_chain = prompt | llm.with_structured_output(
    TableSelection,
    method="function_calling"
)


# 4. 封装 Schema 选择函数
def select_schema(question, db):

    # 获取数据库中真实存在的表
    available_tables = db.get_usable_table_names()

    # 让 DeepSeek 选择需要的表
    result = selector_chain.invoke({
        "table_names": available_tables,
        "question": question
    })

    # 验证模型返回的表名
    selected_tables = list(dict.fromkeys(result.tables))

    invalid_tables = [
        table for table in selected_tables
        if table not in available_tables
    ]

    if invalid_tables:
        raise ValueError(
            f"模型选择了不存在的表：{invalid_tables}"
        )

    if not selected_tables:
        raise ValueError("没有选择有效的数据表")

    # 获取对应表结构
    schema = db.get_table_info(selected_tables)

    return {
        "tables": selected_tables,
        "reason": result.reason,
        "schema": schema
    }
