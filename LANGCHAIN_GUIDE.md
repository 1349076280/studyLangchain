# LangChain 简易入门指南 (v0.3 版)

LangChain 是一个强大的框架，用于开发由大语言模型（LLM）驱动的应用程序。在 **LangChain 0.3** 版本中，框架全面拥抱了 **Pydantic v2**，并进一步优化了包结构和生态系统，使构建聊天机器人、RAG 应用和智能体（Agents）更加高效。

## 1. 核心概念

LangChain 0.3 继续沿用了组件化的设计理念：

- **langchain-core**: 核心包，定义了所有基础抽象（如 `Runnable`, `BaseMessage`）。
- **Models (模型)**: 应用程序的大脑。
  - `ChatModel`: 专门用于对话的模型接口。推荐使用独立的集成包（如 `langchain-openai`）。
- **Prompts (提示词)**: 告诉模型要做什么。
  - `ChatPromptTemplate`: 用于生成提示词的模板，支持多角色的消息列表。
- **Output Parsers (输出解析器)**: 处理模型的原始输出。
  - `StrOutputParser`: 将模型的输出对象转换为简单的字符串。
- **LCEL (LangChain Expression Language)**:
  - 一种声明式的链式调用语法，通过管道符 `|` 将组件连接起来。这是 LangChain 的核心编程范式。

## 2. 快速上手示例

以下示例基于 LangChain 0.3 标准写法。

### 安装

LangChain 0.3 支持 Pydantic v2，请确保你的环境兼容。

```bash
pip install langchain langchain-openai python-dotenv
```

### 代码示例

```python
import os
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

# 1. 加载环境变量 (需要设置 OPENAI_API_KEY)
load_dotenv()

# 2. 初始化模型
# LangChain 0.3 中，ChatOpenAI 位于 langchain_openai 包中
model = ChatOpenAI(model="gpt-3.5-turbo")

# 3. 创建提示词模板
# 使用 from_template 快速创建
prompt = ChatPromptTemplate.from_template("请给我讲一个关于 {topic} 的笑话。")

# 4. 创建链 (Chain)
# 使用 LCEL 语法: Prompt -> Model -> OutputParser
chain = prompt | model | StrOutputParser()

# 5. 调用链
result = chain.invoke({"topic": "程序员"})
print(result)
```

## 3. 进阶：LangServe

**LangServe** 是将 LangChain 应用部署为 REST API 的最佳实践工具。在 0.3 版本中，它依然是生态系统的重要组成部分。

### LangServe 示例

```python
from fastapi import FastAPI
from langserve import add_routes

app = FastAPI()

# 自动生成标准 API 接口，包括 /invoke, /batch, /stream 等
add_routes(
    app,
    chain,
    path="/joke",
)

# 启动后访问 http://localhost:8000/joke/playground/ 即可使用调试台
```

## 4. 0.3 版本的新变化与常用场景

- **全面支持 Pydantic v2**: 不再依赖 Pydantic v1，性能更好，与现代 Python 生态兼容性更强。
- **生态系统拆分**: 更多集成被移至独立的包（如 `langchain-openai`, `langchain-anthropic`），`langchain-community` 仅保留社区维护的集成。
- **RAG (检索增强生成)**: 依然是核心场景，结合 `langchain-text-splitters` 和向量数据库使用。
- **Agents 与 LangGraph**:
  - 在 LangChain 0.3 中，构建复杂的、有状态的 Agent **强烈推荐使用 [LangGraph](https://langchain-ai.github.io/langgraph/)**。
  - LangGraph 提供了更底层的控制力，支持循环（Cycles）、持久化记忆和多 Agent 协作，是 LangChain 生态中构建 Agent 的新标准。

## 5. 学习资源

- [LangChain 官方文档 (v0.3)](https://python.langchain.com/docs/introduction/)
- [LangGraph 文档](https://langchain-ai.github.io/langgraph/) - 构建 Agent 必读
- [LangChain 中文网](https://www.langchain.com.cn/)

---

_本文档更新于 2025 年，适用于 LangChain 0.3.x 版本。_
