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

# 生成SQL
def generate_sql(question: str, schema:str) -> str:

    # Invoke the SQL generation chain
    sql = sql_chain.invoke({
        # str
        "question": question,
        # str
        "schema": schema
    })

    # Return generated SQL as a string
    return sql

# 修复SQL
def repair_sql(
    question: str,
    schema: str,
    previous_sql: str,
    error_message: str
) -> str:
    """
    Repair SQL based on database execution errors.
    """

    # 1. Create repair prompt
    repair_prompt = ChatPromptTemplate.from_messages([
        (
            "system",
            """
            You are a SQLite SQL debugging expert.

            Rules:
            1. Only generate SELECT queries.
            2. Only use tables and columns in the schema.
            3. Correct the SQL according to the error.
            4. Do not modify database data.
            5. Return SQL only.
            6. Do not use Markdown code blocks.

            Database Schema:
            {schema}
            """
        ),
        (
            "human",
            """
            Original question:
            {question}

            Previous SQL:
            {previous_sql}

            Execution error:
            {error_message}

            Please repair the SQL.
            """
        )
    ])

    # 2. Create repair chain
    repair_chain = (
        repair_prompt
        | llm
        | StrOutputParser()
    )

    # 3. Invoke repair chain
    repaired_sql = repair_chain.invoke({
        "question": question,
        "schema": schema,
        "previous_sql": previous_sql,
        "error_message": error_message
    })

    # 4. Return repaired SQL
    return repaired_sql.strip()


# 检查SQL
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






