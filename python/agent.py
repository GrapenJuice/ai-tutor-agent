# -*- coding: utf-8 -*-
"""
AI 助教智能答疑 Agent —— 核心（第一阶段，零依赖可跑）

只依赖 openai + python-dotenv 两个包；题库先用内存 list 顶着，
第二阶段再换 MySQL / Redis（见 agent_sqlite.py 与 README）。

跑法：
    export DEEPSEEK_API_KEY=sk-xxx   # 或写到 .env 文件
    python agent.py
"""
import json
import os

from dotenv import load_dotenv
from openai import OpenAI

# 读取本脚本同目录的 .env（保证任何 cwd 下都能找到）
load_dotenv(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".env"))

_API_KEY = os.environ.get("DEEPSEEK_API_KEY")
if not _API_KEY or _API_KEY == "sk-你的key":
    raise SystemExit(
        "未检测到 DEEPSEEK_API_KEY：请复制 .env.example 为 .env，并填入你的 DeepSeek Key\n"
        "获取地址：https://platform.deepseek.com"
    )

client = OpenAI(
    api_key=_API_KEY,
    base_url="https://api.deepseek.com",
)

# ---------------------------------------------------------------
# 题库（内存版）——第二阶段替换为 MySQL 查询
# ---------------------------------------------------------------
QUESTION_BANK = [
    {
        "id": 1, "title": "TCP 三次握手的过程", "topic": "计算机网络",
        "answer": "SYN -> SYN+ACK -> ACK，三次握手是为了确认双方收发能力正常。",
        "analysis": "第一次：客户端发 SYN；第二次：服务端回 SYN+ACK；第三次：客户端发 ACK。两次握手无法防止已失效连接请求的重复。",
    },
    {
        "id": 2, "title": "进程与线程的区别", "topic": "操作系统",
        "answer": "进程是资源分配的基本单位，线程是 CPU 调度的基本单位；同一进程内线程共享地址空间。",
        "analysis": "进程间资源隔离、切换开销大；线程共享堆/全局变量、切换开销小，但需注意同步与竞态。",
    },
    {
        "id": 3, "title": "HTTP 与 HTTPS 的区别", "topic": "计算机网络",
        "answer": "HTTPS = HTTP + TLS，对传输内容加密并做服务器身份认证，默认端口 443。",
        "analysis": "HTTP 明文传输、易被嗅探与篡改；HTTPS 通过证书认证身份 + 对称/非对称加密保证机密性与完整性。",
    },
    {
        "id": 4, "title": "什么是死锁及四个必要条件", "topic": "操作系统",
        "answer": "死锁是多个进程互相等待对方持有的资源。四条件：互斥、占有且等待、不可剥夺、循环等待。",
        "analysis": "破坏任一条件即可预防死锁，如按顺序加锁破坏循环等待。",
    },
]

# ---------------------------------------------------------------
# ① 工具定义（让 LLM 知道它能调什么）
# ---------------------------------------------------------------
TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "search_questions",
            "description": "按关键词搜索题库，返回匹配题目、答案与解析",
            "parameters": {
                "type": "object",
                "properties": {"keyword": {"type": "string"}},
                "required": ["keyword"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "explain_wrong_answer",
            "description": "按题目 ID 返回某道题的错题详解",
            "parameters": {
                "type": "object",
                "properties": {"question_id": {"type": "integer"}},
                "required": ["question_id"],
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "recommend_path",
            "description": "按知识点生成学习路径建议",
            "parameters": {
                "type": "object",
                "properties": {"topic": {"type": "string"}},
                "required": ["topic"],
            },
        },
    },
]


# ---------------------------------------------------------------
# ② 工具的实际实现
# ---------------------------------------------------------------
def search_questions(keyword: str) -> str:
    hits = [
        q for q in QUESTION_BANK
        if keyword in q["title"] or keyword in q["topic"]
    ]
    return json.dumps(hits, ensure_ascii=False)


def explain_wrong_answer(question_id: int) -> str:
    q = next((x for x in QUESTION_BANK if x["id"] == question_id), None)
    return json.dumps(q, ensure_ascii=False) if q else "未找到该题"


def recommend_path(topic: str) -> str:
    plan = {
        "计算机网络": "① 先过 TCP/IP 分层模型 → ② 抓包理解三次握手/TLS → ③ 做 HTTP/HTTPS 对比实验",
        "操作系统": "① 进程/线程概念 → ② 同步互斥与死锁 → ③ 虚拟内存与页面置换",
    }
    return json.dumps(
        {"topic": topic, "path": plan.get(topic, "建议先看教材目录，再按章节做实验巩固")},
        ensure_ascii=False,
    )


FUNC_MAP = {
    "search_questions": search_questions,
    "explain_wrong_answer": explain_wrong_answer,
    "recommend_path": recommend_path,
}


# ---------------------------------------------------------------
# ③ 核心 tool calling 循环
# ---------------------------------------------------------------
def chat(user_msg: str, history: list) -> str:
    messages = [
        {
            "role": "system",
            "content": (
                "你是大学课程助教。回答学生问题前，先调用工具查题库获取准确答案，"
                "不要凭空编造；若工具没有相关结果，就明确说没有查到。"
            ),
        }
    ]
    messages += history + [{"role": "user", "content": user_msg}]

    resp = client.chat.completions.create(
        model="deepseek-chat", messages=messages, tools=TOOLS
    )
    msg = resp.choices[0].message

    while msg.tool_calls:  # LLM 想调工具就循环
        messages.append(msg)  # 回填带 tool_calls 的 assistant 消息
        for tc in msg.tool_calls:
            fn = FUNC_MAP[tc.function.name]
            args = json.loads(tc.function.arguments)
            result = fn(**args)  # 真正执行工具
            messages.append(
                {"role": "tool", "tool_call_id": tc.id, "content": result}
            )
        resp = client.chat.completions.create(
            model="deepseek-chat", messages=messages, tools=TOOLS
        )
        msg = resp.choices[0].message
    return msg.content


if __name__ == "__main__":
    history = []
    print("AI 助教已就绪（输入 exit 退出）")
    while True:
        q = input("\n你问：")
        if q.strip().lower() in ("exit", "quit"):
            break
        a = chat(q, history)
        print("助教：", a)
        history += [
            {"role": "user", "content": q},
            {"role": "assistant", "content": a},
        ]
