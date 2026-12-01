from pathlib import Path

from langchain_community.utilities import SQLDatabase

from tools.schema_selector import select_schema
from agent.sql_generator import generate_sql, validate_sql

# 1. 获取项目路径
PROJECT_ROOT = Path(__file__).resolve().parent

# 2. 连接 Chinook 数据库
db_path = PROJECT_ROOT / "data" / "chinook.db"

db = SQLDatabase.from_uri(
    f"sqlite:///{db_path.as_posix()}"
)


# 3. 获取用户问题
question = input("请输入你的数据库查询需求：")


# 4. 动态选择 Schema
schema_result = select_schema(
    question=question,
    db=db
)

print("\n选择的数据表：")
print(schema_result["tables"])

print("\n选择理由：")
print(schema_result["reason"])


# 5. 根据 Schema 生成 SQL
sql = generate_sql(
    question=question,
    schema=schema_result["schema"]
)

print("\n生成的 SQL：")
print(sql)


# 6.1 执行 SQL
print("\n查询结果：")

# 6.2 Validate SQL
validate_sql = validate_sql(sql)

print("\nSQL 基础校验通过")

# 7. Excute SQL
result = db.run(validate_sql)

print("\n 查询结果")
print(result)

# # 基础安全检查：当前阶段只允许 SELECT
# normalized_sql = sql.strip()
#
# if not normalized_sql.lower().startswith("select"):
#     raise ValueError("安全限制：当前只允许 SELECT 查询")
#
# result = db.run(normalized_sql)

# # 7. 输出查询结果
# print(result)



