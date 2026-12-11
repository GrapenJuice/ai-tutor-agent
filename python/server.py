# -*- coding: utf-8 -*-
"""
AI 助教 —— HTTP 服务版（FastAPI）

跑法：
    uvicorn server:app --reload --port 8001
然后浏览器打开 http://127.0.0.1:8001 即可在网页里聊天。

（复用 agent.py 的 chat() 与工具定义）
"""
import os
from typing import List, Dict

from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

from agent import chat

load_dotenv()

app = FastAPI(title="AI 助教")


class ChatReq(BaseModel):
    message: str
    history: List[Dict[str, str]] = []


@app.post("/chat")
def do_chat(req: ChatReq):
    reply = chat(req.message, req.history)
    return {"reply": reply}


INDEX_HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>AI 助教</title>
<style>
  body { font-family: "Microsoft YaHei", sans-serif; background: #f5f6f7; margin: 0; }
  .wrap { max-width: 720px; margin: 24px auto; background: #fff; border-radius: 12px;
          box-shadow: 0 2px 12px rgba(0,0,0,.08); overflow: hidden; }
  h1 { margin: 0; padding: 16px 20px; font-size: 18px; background: #1a5fb4; color: #fff; }
  #box { height: 420px; overflow-y: auto; padding: 16px 20px; }
  .msg { margin: 8px 0; padding: 8px 12px; border-radius: 8px; max-width: 80%; white-space: pre-wrap; }
  .user { background: #e8f0fe; margin-left: auto; }
  .bot { background: #f1f3f4; }
  .bar { display: flex; padding: 12px; border-top: 1px solid #eee; }
  input { flex: 1; padding: 10px; border: 1px solid #ddd; border-radius: 6px; font-size: 14px; }
  button { margin-left: 8px; padding: 0 20px; border: none; background: #1a5fb4; color: #fff;
           border-radius: 6px; cursor: pointer; font-size: 14px; }
</style>
</head>
<body>
<div class="wrap">
  <h1>AI 助教 · 智能答疑</h1>
  <div id="box"></div>
  <div class="bar">
    <input id="in" placeholder="问点课程问题，比如：讲讲三次握手" />
    <button onclick="send()">发送</button>
  </div>
</div>
<script>
let history = [];
function add(text, who) {
  const d = document.createElement('div');
  d.className = 'msg ' + who;
  d.textContent = text;
  document.getElementById('box').appendChild(d);
  document.getElementById('box').scrollTop = 1e9;
}
async function send() {
  const inp = document.getElementById('in');
  const q = inp.value.trim();
  if (!q) return;
  add('你：' + q, 'user');
  inp.value = '';
  const r = await fetch('/chat', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({message: q, history: history})
  });
  const data = await r.json();
  add('助教：' + data.reply, 'bot');
  history.push({role: 'user', content: q}, {role: 'assistant', content: data.reply});
}
document.getElementById('in').addEventListener('keydown', e => { if (e.key === 'Enter') send(); });
</script>
</body>
</html>"""


@app.get("/", response_class=HTMLResponse)
def index():
    return INDEX_HTML


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8001)
