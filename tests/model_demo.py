from dotenv import load_dotenv
from langchain_deepseek import ChatDeepSeek

# 1. 加载环境变量
load_dotenv()

# 2. 初始化模型
llm = ChatDeepSeek(
    model="deepseek-chat",
    temperature=0,
    max_retries=2
)

# 3. 定义消息
messages = [
    (
        "system",
        "你是一名专业的 SQL 数据库助手，擅长 SQLite。"
    ),
    (
        "human",
        "请解释 SQL 中 GROUP BY 的作用，并给出一个例子。"
    )
]

# 4. 调用模型
response = llm.invoke(messages)

# 5. 输出模型回答
print(response.content)

# 6. 查看 Token 使用情况
print("\nToken Usage:")
print(response.usage_metadata)

