import sqlglot
from sqlglot import exp
from sqlglot.errors import ParseError
from sqlglot.optimizer import traverse_scope


# 修改这里的函数签名 -->
# def validate_sql(sql: str) -> str:    --> def validate_sql(sql: str, allowed_tables: set[str]) -> str:
def validate_sql(sql: str, allowed_tables: set[str]) -> str:
    """
    Validate SQL syntax and enforce read-only SELECT queries.
    """

    # 1. Remove leading and trailing whitespace
    normalized_sql = sql.strip()

    if not normalized_sql:
        raise ValueError("SQL cannot be empty")

    # 2. Parse SQL using SQLite dialect
    try:
        # read = "sqlite"  --> 使用 SQLite 方言解析 SQL
        statements = sqlglot.parse(normalized_sql,read="sqlite")
    except ParseError as e:
        raise ValueError(f"SQL syntax error: {e}") from e

    # 3. Only allow one SQL statement
    # TODO 这里会出现别的其他情况?
    if len(statements) != 1 or statements[0] is None:
        raise ValueError("Only one SQL statement is allowed")

    # 4. Get parsed SQL expression
    tree = statements[0]

    # 5. Only allow SELECT queries
    if not isinstance(tree, exp.Query):
        raise ValueError("Only SELECT queries are allowed")

    # 忽略大小写
    allowed = {name.casefold() for name in allowed_tables}

    for scope in traverse_scope(tree):
        for _, source in scope.selected_sources.values():
            if isinstance(source, exp.Table):
                if source.name.casefold() not in allowed:
                    raise ValueError(f"Table is not allowed: {source.name}")


    # 6. Return validated SQL
    return normalized_sql
