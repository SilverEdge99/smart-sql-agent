from pathlib import Path

from dotenv import load_dotenv
from langchain_community.utilities import SQLDatabase
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_deepseek import ChatDeepSeek

# 1. 初始化项目环境
PROJECT_ROOT = Path(__file__).resolve().parents[1]
load_dotenv(PROJECT_ROOT / ".env")

# 2. 连接数据库
db_path = PROJECT_ROOT / "data" / "chinook.db"

if not db_path.exists():
    raise FileNotFoundError(db_path)

db = SQLDatabase.from_uri(
    f"sqlite:///{db_path.as_posix()}",
    # TODO: 理解这里的参数
    # NOTE: SQLDatabase.from_uri() 用于创建数据库连接封装对象
    #
    # 常用参数：
    # sample_rows_in_table_info: 每张表的示例数据行数，默认3
    # include_tables: 仅包含指定表
    # ignore_tables: 排除指定表
    # indexes_in_table_info: 是否获取索引信息
    # custom_table_info: 自定义表描述
    # view_support: 是否支持数据库视图
    # lazy_table_reflection: 是否延迟加载表结构
    #
    # WHY: 当前设置为0，仅获取表结构，
    # 减少Prompt Token消耗和真实数据暴露。
    #
    # REFERENCE:
    # https://reference.langchain.com/python/langchain-community/utilities/sql_database/SQLDatabase

    sample_rows_in_table_info=0
)

# 3. 获取数据库 Schema
schema = db.get_table_info()

# 4. 初始化模型
llm = ChatDeepSeek(
    # TODO 这里model的选择 deepseek-chat和其他模型在这里的区别
    #
    # NOTE: DeepSeek 模型选择
    # deepseek-chat: 旧版非思考模式，适合简单任务
    # deepseek-reasoner: 旧版思考模式，适合复杂推理
    # deepseek-flash: 当前效率优先模型
    # deepseek-v4-pro: 当前能力优先模型
    #
    # WHY: 当前任务为自然语言转 SQL（Text-to-SQL）
    # 优先使用非思考模式，降低延迟和 Token 消耗
    #
    # temperature: 控制采样随机性
    # 0.0: SQL 生成、结构化数据提取
    # 0.7: 开放式问答
    # 1.0: 创意生成
    # 注意：思考模式下 temperature 不生效
    #
    # REFERENCE:
    # https://api-docs.deepseek.com/
    # model = "deepseek-chat",
    model = "deepseek-flash",
    temperature=0
)

# 5. 创建Prompt模板
# TODO 这里的模板有哪些类型, 从哪里查看


# NOTE: LangChain 支持的主要 Prompt 模板类型
# 1. PromptTemplate: 普通文本提示词模板
# 2. ChatPromptTemplate: 多角色对话提示词模板
# 3. FewShotPromptTemplate: 包含少量示例的文本模板
# 4. FewShotChatMessagePromptTemplate: 少样本对话模板
# 5. MessagesPlaceholder: 动态插入历史消息的占位组件
#
# ChatPromptTemplate 支持的常用消息角色：
# - system: 定义系统角色、规则和约束
# - human / user: 用户输入
# - ai / assistant: AI 历史回答或示例回答
# - placeholder: 动态插入消息列表
#
# 当前项目使用 system + human 生成 SQL
# 后续可添加 ai 提供 SQL 示例，提高生成准确率
# 后续可添加 MessagesPlaceholder 实现多轮对话
#
# 官方文档：https://reference.langchain.com/python/langchain_core/prompts/


prompt = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            """
            你是一名专业的 SQLite 数据库助手。
    
            请根据提供的数据库 Schema 生成 SQL。
    
            要求：
            1. 只能生成 SELECT 查询。
            2. 不允许虚构表名和字段名。
            3. 不允许修改或删除数据。
            4. 只输出 SQL，不需要解释。
            5. 不要使用 Markdown 代码块。
    
            数据库 Schema：
            {schema}
            """
        ),
        (
            "human",
            "{question}"
        )
    ]
)

# 6. 构建 LCEL chain
# TODO 什么是LCEL, 解释一下下面的语法
# 解释: LCEL  --> Langchain Expression Language,   "|" (Runnable Sequence) 将langchain每个节点组合在一起
chain =prompt | llm | StrOutputParser()

# 7. 获取用户问题
question = input("请输入你的问题: ")

# 8. 调用Chain
sql = chain.invoke({
    "schema": schema,
    "question": question
})

# 9. 输出生成的 SQL
print("\n生成的 SQL: ")
print(sql)