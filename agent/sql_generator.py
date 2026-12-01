from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_deepseek import ChatDeepSeek

# 1. 初始化模型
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

# 2. 创建 SQL Prompt
sql_prompt = ChatPromptTemplate.from_messages([
    (
        "system",
        """
        你是一名专业的 SQLite SQL 工程师。

        根据提供的数据库 Schema 生成 SQL。

        规则：
        1. 只允许生成 SELECT 查询。
        2. 只能使用提供的真实表名和字段名。
        3. 正确使用 JOIN 和 GROUP BY。
        4. 不允许虚构字段。
        5. 只返回 SQL，不要解释。
        6. 不要使用 Markdown 代码块。

        数据库 Schema：
        {schema}
        """
    ),
    (
        "human",
        "{question}"
    )
])

# 3. 创建 LCEL Chain
sql_chain = (
    sql_prompt
    | llm
    | StrOutputParser()
)

def generate_sql(question, schema):
    sql = sql_chain.invoke({
        #TODO 这里如何判断需要定义哪些参数
        "question": question,
        "schema": schema
    })

    #TODO 这里sql是什么数据结构,   str, dict?
    return sql

# TODO 目前只能保证select读取没有问题, 现在怎天update, insert, delete相关逻辑
def validate_sql(sql: str) -> str:
    # Remove withespace
    normalized_sql = sql.strip()

    # Check whether SQL is empty
    if not normalized_sql:
        raise ValueError("SQL 不能为空")

    # Basic Select check
    if not normalized_sql.upper().startswith("SELECT"):
        raise ValueError("当前系统只允许 SELECT 查询")

    return normalized_sql






