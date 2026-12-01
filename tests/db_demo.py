
from pathlib import Path

# 导入 LangChain 数据库工具
from langchain_community.utilities import SQLDatabase

def main():
    # 1. 获取项目根目录
    project_root = Path(__file__).resolve().parents[1]

    # 2. 获取数据库路径
    db_path = project_root / "data" / "chinook.db"

    # 3. 检查数据库文件
    if not db_path.is_file():
        raise FileNotFoundError(f"数据库不存在: {db_path}")

    print("数据库文件检查成功！")

    # 4. 建立数据库连接
    db = SQLDatabase.from_uri(
        f"sqlite:///{db_path.as_posix()}"
    )

    print("\n数据库连接成功！")
    print("数据库类型:", db.dialect)

    # 5. 获取数据库表
    tables = db.get_usable_table_names()

    print("\n数据库中的表:")
    for table in tables:
        print(table)

    # 6. 获取 Customer 表结构
    print("\nCustomer 表结构:")
    print(db.get_table_info(["Customer"]))

    # 7. 执行 SQL 查询
    sql = """
    SELECT CustomerId, FirstName, LastName, Country
    FROM Customer
    LIMIT 5;
    """

    print("\n前五位客户:")
    result = db.run(sql)
    print(result)


if __name__ == "__main__":
    main()
