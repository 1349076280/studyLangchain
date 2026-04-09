# LangGraph 入门指南：构建有状态、循环的智能体

**LangGraph** 是 LangChain 生态系统中的一个高级库，专门用于构建 **有状态（Stateful）**、**多智能体（Multi-Agent）** 和 **循环（Cyclic）** 的复杂应用。

如果说 LangChain 的 Chain 是一条单行道（DAG，有向无环图），那么 LangGraph 就是一个复杂的交通网络，允许车辆（数据）在路口掉头、循环行驶，并根据红绿灯（条件）选择路线。

## 1. 为什么需要 LangGraph？

在构建简单的 RAG 或问答系统时，标准的 LangChain Chain 就足够了。但在构建 **Agent（智能体）** 时，我们经常遇到以下需求：

1.  **循环 (Cycles)**: Agent 需要反复思考、调用工具、观察结果，直到任务完成。标准的 Chain 很难优雅地实现这种“思考-行动-观察”的循环。
2.  **状态持久化 (Persistence)**: 需要保存对话历史、中间步骤的结果，甚至在任务中途暂停（例如等待人工审批），稍后继续执行。
3.  **多角色协作 (Multi-Agent)**: 需要多个专门的 Agent（例如一个写代码，一个写测试）互相交互。

LangGraph 正是为了解决这些问题而生的。

## 2. 核心概念

LangGraph 基于 **图论 (Graph Theory)** 的概念：

*   **State (状态)**: 图的“记忆”。它是一个数据结构（通常是 `TypedDict` 或 Pydantic 模型），在图的各个节点之间传递。每个节点都可以读取和更新这个状态。
*   **Nodes (节点)**: 图的“执行者”。它们是 Python 函数，接收当前状态，执行某些逻辑（如调用 LLM、运行代码），并返回更新后的状态。
*   **Edges (边)**: 图的“路径”。
    *   **Normal Edges**: 节点 A 执行完，直接去节点 B。
    *   **Conditional Edges**: 节点 A 执行完，根据结果（如 LLM 决定调用哪个工具），动态决定去节点 B 还是节点 C。

## 3. 快速上手示例：一个简单的 ReAct Agent

这个示例展示了如何用 LangGraph 构建一个能够使用工具的 Agent。

### 安装

```bash
pip install langgraph langchain-openai
```

### 代码实现

```python
import operator
from typing import Annotated, List, TypedDict, Union

from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain_core.messages import BaseMessage, HumanMessage, AIMessage

from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode

# 1. 定义工具
@tool
def search(query: str):
    """当需要查询实时信息时使用"""
    return f"关于 {query} 的搜索结果：LangGraph 是构建 Agent 的新标准。"

tools = [search]
tool_node = ToolNode(tools)

# 2. 定义状态 (State)
# 使用 add_messages reducer，这样新消息会追加到列表中，而不是覆盖
from langgraph.graph.message import add_messages
class AgentState(TypedDict):
    messages: Annotated[List[BaseMessage], add_messages]

# 3. 定义节点逻辑 (Nodes)
model = ChatOpenAI(model="gpt-3.5-turbo").bind_tools(tools)

def call_model(state: AgentState):
    messages = state["messages"]
    response = model.invoke(messages)
    return {"messages": [response]}

def should_continue(state: AgentState):
    last_message = state["messages"][-1]
    # 如果 LLM 返回了 tool_calls，说明需要执行工具 -> 跳转到 'tools' 节点
    if last_message.tool_calls:
        return "tools"
    # 否则任务结束 -> 跳转到 END
    return END

# 4. 构建图 (Graph)
workflow = StateGraph(AgentState)

# 添加节点
workflow.add_node("agent", call_model)
workflow.add_node("tools", tool_node)

# 设置入口点
workflow.set_entry_point("agent")

# 添加边
# 逻辑：agent -> (判断) -> tools 或 END
#      tools -> agent (执行完工具后，把结果回传给 agent 继续思考)
workflow.add_conditional_edges(
    "agent",
    should_continue,
    {
        "tools": "tools", 
        END: END
    }
)
workflow.add_edge("tools", "agent")

# 5. 编译图
app = workflow.compile()

# 6. 运行
inputs = {"messages": [HumanMessage(content="LangGraph 是什么？")]}
for output in app.stream(inputs):
    # stream() 会逐步输出图的执行过程
    for key, value in output.items():
        print(f"Node '{key}':")
        print(value)
        print("----")
```

## 4. 关键特性：LangGraph vs AgentExecutor

在 LangChain 旧版本中，我们使用 `AgentExecutor` 来运行 Agent。现在，**LangGraph 是官方推荐的替代方案**。

| 特性 | AgentExecutor (旧) | LangGraph (新) |
| :--- | :--- | :--- |
| **控制流** | 硬编码的“思考-行动”循环，难以修改 | **完全可自定义的图结构**，可以任意设计循环和分支 |
| **状态管理** | 隐式状态，难以访问中间数据 | **显式状态 (State)**，完全透明，可随时读取和修改 |
| **人工介入** | 很难实现 | **原生支持 (Human-in-the-loop)**，可以在图的任意节点暂停，等待人工确认后再继续 |
| **调试** | 黑盒，很难调试 | 结合 **LangSmith**，可以看到图的完整执行路径 |

## 5. 什么时候使用 LangGraph？

*   当你需要构建一个能够**循环思考**的 Agent 时。
*   当你需要**多 Agent 协作**（例如一个规划者、一个执行者）时。
*   当你需要**人工介入**（例如 Agent 决定退款，必须先经过人工审批）时。
*   当你发现标准的 `AgentExecutor` 太死板，无法满足你的业务逻辑时。

## 6. 学习资源

*   [LangGraph 官方文档](https://langchain-ai.github.io/langgraph/)
*   [LangGraph 示例集 (GitHub)](https://github.com/langchain-ai/langgraph/tree/main/examples)
