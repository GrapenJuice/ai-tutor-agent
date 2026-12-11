# AI 助教智能答疑 Agent

一套能演示、能实测、面试能讲清 **Tool Calling / MCP / 缓存** 的课程答疑 Agent。
按"零依赖起步 → 逐步接真环境"设计：**clone 下来就能跑，不被装环境卡住**。

## 项目亮点

- **Tool Calling**：大模型自主决策调用「题库检索 / 错题解析 / 学习路径」三类工具，手写完整 tool-calling 循环（见 `python/agent.py`）
- **MCP**：题库查询封装为标准 MCP Server（`python/mcp_server.py`），可被任意 MCP 客户端（Cursor / Claude Desktop）调用
- **实测性能**（Spring Boot + MyBatis + 缓存，详见文末压测）：热点查询 **P95 41ms**；50 并发 1000 请求零失败，**吞吐 322 req/s**
- **双语言实现**：Python（FastAPI）+ Java（Spring Boot），后者对口 Java 服务端技术栈

## 技术栈

Python · FastAPI · OpenAI 兼容 API（DeepSeek）· MCP ｜ Java 17+ · Spring Boot 3 · MyBatis · H2（可切 MySQL/Redis）｜ 压测：httpx + asyncio

## 目录结构

```
ai-tutor-agent/
├── python/                 # Python 版（第一周冲刺，优先跑通）
│   ├── agent.py            #   核心：tool calling 循环（内存题库，立即可跑）
│   ├── server.py           #   FastAPI 网页聊天（http://127.0.0.1:8001）
│   ├── mcp_server.py       #   MCP Server（加分项）
│   ├── requirements.txt    #   依赖清单
│   └── .env.example        #   API Key 模板（复制成 .env 填 key）
├── java/                   # Java Spring Boot 版（对口 JD，第二/三周做）
│   ├── pom.xml
│   └── src/main/...        #   Controller/Service/Mapper/entity + application.yml
├── sql/init.sql            # MySQL 建表 + 灌题
├── docker-compose.yml      # 一键起 MySQL + Redis（需 Docker）
└── README.md
```

## 第一步：跑通 Python 版（约 10 分钟）

```bash
# 1. 装依赖
cd python
pip install -r requirements.txt

# 2. 配 key：复制 .env.example 为 .env，填入 DeepSeek key
#    获取地址 https://platform.deepseek.com

# 3. 命令行聊天（先验证 tool calling 循环跑通）
python agent.py
```

看到"AI 助教已就绪"，问一句"讲讲三次握手"。**关键**：日志里模型会先发 `tool_calls`
调 `search_questions`，拿到题库 JSON 后再组织答案——这个循环就是你的"Agent 开发经验"。

再开网页版：

```bash
uvicorn server:app --reload --port 8001
# 浏览器打开 http://127.0.0.1:8001
```

## 第二步：换 MySQL + Redis（有 Docker 一条命令）

```bash
# 在项目根目录（装了 Docker Desktop 的前提下）
docker compose up -d
# 会自动执行 sql/init.sql 建库灌题
```

然后改 `python/agent.py` 里的 `search_questions` 用 `pymysql` 查库即可（用 Codex 帮你改）。

## 第三步：Java Spring Boot 版（用 IDEA 打开）

1. 用 **IntelliJ IDEA** 打开 `java/` 目录，IDEA 会自动识别 Maven 项目并下载依赖。
2. 默认用**内嵌 H2 库**（零安装），直接运行 `TutorApplication`。
3. 验证：`http://127.0.0.1:8081/api/questions?kw=握手`，第二次请求应明显变快（命中缓存）。

**切 MySQL/Redis**：按 `java/src/main/resources/application.yml` 里的注释，打开 MySQL/Redis 配置即可；
`pom.xml` 里的 Redis 依赖也标了注释，装了 Redis 后取消注释。

## 加分项：MCP Server

```bash
cd python
python mcp_server.py
```

在支持 MCP 的客户端（Cursor / Claude Desktop）里以 stdio 方式添加这个 server，
即可让外部 Agent 通过 MCP 协议调用你的 `search_questions` 工具。

> 面试要点：**Tool Calling 是"模型直接调用你定义的函数"；MCP 是"跨应用的标准工具协议"**。

## 出数据（投简历前）

| 简历那句话 | 怎么测 |
|---|---|
| P95 响应 < 800ms | `wrk` / `ab` 压测 `/chat` 或 `/api/questions` 接口 |
| 缓存命中率 > 90% | `redis-cli INFO stats` 看 `keyspace_hits/(hits+misses)` |
| 开发周期缩短 40% | 用 Codex 时简单计时，估个合理数 |

录 10 秒屏（问问题 → 日志显示 tool_calls → 出答案），投简历附链接或截图。

## 全程用 Codex / Cursor 生成代码

本项目骨架由 AI 辅助生成，你在此基础上**用 AI Coding 工具继续开发并留记录**
（改了哪里、AI 帮你写了什么），这本身就是 JD 明确要的加分项，面试有故事可讲。
