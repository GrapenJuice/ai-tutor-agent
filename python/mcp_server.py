# -*- coding: utf-8 -*-
"""
AI 助教 —— MCP Server（加分项）

把「题库查询」封装成标准 MCP Tool，供任何支持 MCP 的客户端
（Cursor / Claude Desktop 等）通过 MCP 协议调用。

跑法：
    python mcp_server.py
然后在 MCP 客户端里添加这个 server（stdio 方式）即可。

依赖：pip install mcp
"""
from mcp.server.fastmcp import FastMCP

from agent import QUESTION_BANK  # 复用题库（第二阶段接 MySQL）

mcp = FastMCP("question-bank")


@mcp.tool()
def search_questions(keyword: str) -> str:
    """按关键词搜索题库，返回匹配题目、答案与解析"""
    import json

    hits = [
        q for q in QUESTION_BANK
        if keyword in q["title"] or keyword in q["topic"]
    ]
    return json.dumps(hits, ensure_ascii=False)


@mcp.tool()
def count_questions() -> int:
    """返回题库中的题目总数"""
    return len(QUESTION_BANK)


if __name__ == "__main__":
    mcp.run()
