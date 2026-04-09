# Python + LangChain 基础项目

这是一个基于 Python 和 LangChain 的基础后端项目，使用 FastAPI 和 LangServe 提供 API 服务。

## 目录结构

```
backend/
  ├── main.py           # 主程序入口，包含 LangChain 逻辑和 FastAPI 服务
  ├── requirements.txt  # 依赖列表
  ├── .env.example      # 环境变量示例
```

## 快速开始

1. **进入后端目录**

   ```bash
   cd backend
   ```

2. **创建虚拟环境 (可选但推荐)**

   ```bash
   python -m venv venv
   # Windows
   .\venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   ```

3. **安装依赖**

   ```bash
   pip install -r requirements.txt
   ```

4. **配置环境变量**

   复制 `.env.example` 为 `.env` 并填入你的 API Key：

   ```bash
   cp .env.example .env
   ```

   在 `.env` 文件中设置 `OPENAI_API_KEY`。

5. **运行服务**

   ```bash
   python main.py
   ```

   服务将在 `http://localhost:8000` 启动。

6. **访问文档**

   - Swagger UI: [http://localhost:8000/docs](http://localhost:8000/docs)
   - LangServe Playground: [http://localhost:8000/chain/playground/](http://localhost:8000/chain/playground/)

## 功能

- 提供了一个简单的问答接口 `/chain`。
- 使用 `LangServe` 自动生成 REST API。
- 遵循 "所有提问都替换成英文提问" 的规则。
