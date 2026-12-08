from pathlib import Path

from langchain_community.utilities import SQLDatabase
from sqlalchemy.exc import SQLAlchemyError

from agent.sql_runner import run_sql_with_repair
from tools.schema_selector import select_schema
from agent.sql_generator import generate_sql, repair_sql
from tools.sql_validator import validate_sql



# 1. 获取项目路径
PROJECT_ROOT = Path(__file__).resolve().parent

# 2. 连接 Chinook 数据库
db_path = PROJECT_ROOT / "data" / "chinook.db"

db = SQLDatabase.from_uri(
    # f"sqlite:///{db_path.as_posix()}?mode=ro&uri=true"
    f"sqlite:///{db_path.as_uri()}?mode=ro&uri=true"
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

# TEMP: 仅用于测试自动修复
# sql = "SELECT CustomerName FROM Customer;"

print("\n生成的 SQL：")
print(sql)

# ---------------------modify3-----------------
# 6. SQL Validation + Execution + self-Correction
max_attempts = 3
current_sql = sql
result = None

result = run_sql_with_repair(
    question=question,
    schema=schema_result["schema"],
    initial_sql=sql,
    allowed_tables=set(schema_result["tables"]),
    db=db,
    repair_fn=repair_sql,
    validate_fn=validate_sql,
)

# for attempt in range(1, max_attempts + 1):
#     print(f"\n========== 第 {attempt} 次尝试 ==========")
#
#     try:
#         # Step 1: Validate SQL
#         # validated_sql = validate_sql(current_sql))
#         validated_sql = validate_sql(current_sql, allowed_tables=set(schema_result["tables"]))
#
#         print("\nSQL 校验通过")
#
#         result = db.run(validated_sql)
#         print("\nSQL 执行成功")
#
#         # Exit retry loop on success
#         break
#
#     except(ValueError, SQLAlchemyError) as e:
#         print(f"SQL 校验或执行失败: {e}")
#
#         # Stop  after reaching retry limit
#         if attempt == max_attempts:
#             raise RuntimeError(
#                 "SQL 自动修复失败, 已达到最大尝试次数"
#             ) from e
#
#         # Step3: Ask DeepSeek to repair SQL
#         print("\n正在调用 DeepSeek 修复 SQL ...")
#
#         current_sql = repair_sql(
#             question=question,
#             schema=schema_result["schema"],
#             previous_sql=current_sql,
#             error_message=str(e)
#         )
#
#         print("\n修复后的 SQL: ")
#         print(current_sql)

# 7. Find Resultf
print("\n========== 最终查询结果 ==========")
print(result)


#------------------------modify2---------------------------------------
# 6.1 执行 SQL
# print("\n查询结果：")
#
# # 6.2 Validate SQL
# validated_sql = validate_sql(sql)
#
# print("\nSQL 基础校验通过")
#
# # 7. Excute SQL
# result = db.run(validated_sql)
#
# print("\n 查询结果")
# print(result)


# ---------------------modify1------------------------------

# # 基础安全检查：当前阶段只允许 SELECT
# normalized_sql = sql.strip()
#
# if not normalized_sql.lower().startswith("select"):
#     raise ValueError("安全限制：当前只允许 SELECT 查询")
#
# result = db.run(normalized_sql)

# # 7. 输出查询结果
# print(result)



