import os
import typing

# Monkey patch for Python 3.9.0b4 compatibility where ForwardRef._evaluate doesn't support recursive_guard
if hasattr(typing, "ForwardRef") and hasattr(typing.ForwardRef, "_evaluate"):
    _original_evaluate = typing.ForwardRef._evaluate
    def _patched_evaluate(self, globalns, localns, recursive_guard=None):
        return _original_evaluate(self, globalns, localns)
    typing.ForwardRef._evaluate = _patched_evaluate

from dotenv import load_dotenv
from fastapi import FastAPI
from langchain_community.chat_models import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langserve import add_routes

# 加载环境变量
load_dotenv()

# 初始化 FastAPI 应用
app = FastAPI(
    title="LangChain Server",
    version="1.0",
    description="A simple API server using LangChain's Runnable interfaces",
)

# 检查 API KEY
if not os.getenv("OPENAI_API_KEY"):
    print("Warning: OPENAI_API_KEY not found in environment variables.")

# 创建模型
# 这里使用 gpt-3.5-turbo，你可以根据需要修改
model = ChatOpenAI(model="gpt-3.5-turbo")

# 创建提示词模板
# 根据规则：所有提问都替换成英文提问
# The prompt template expects a 'question' or 'topic'
prompt = ChatPromptTemplate.from_template("Answer the following question in English: {question}")

# 创建链
chain = prompt | model | StrOutputParser()

# 添加路由
add_routes(
    app,
    chain,
    path="/chain",
)

if __name__ == "__main__":
    import uvicorn
    # 启动服务
    uvicorn.run(app, host="0.0.0.0", port=8000)
