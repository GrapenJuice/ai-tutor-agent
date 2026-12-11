# -*- coding: utf-8 -*-
"""
简易压测脚本：并发请求接口，统计 P50 / P95 / P99 延迟与吞吐量。

用法（在项目 python 目录下，先启动 server）：
    # 压 Python 版 /chat（POST，请求体自动构造）
    python benchmark.py -n 50 -c 5 --question 什么是死锁

    # 压 Java 版接口（URL 带 ? 时自动用 GET）
    python benchmark.py -n 1000 -c 50 --url "http://127.0.0.1:8081/api/questions?kw=握手"

参数：
    -n   总请求数（默认 50）
    -c   并发数（默认 5）
    --url       目标接口（默认 http://127.0.0.1:8001/chat）
    --question  问题文本（用于构造 /chat 的 JSON 请求体）
"""
import argparse
import asyncio
import math
import time

import httpx


async def worker(client, url, payload, use_get, results, sem):
    async with sem:
        t0 = time.perf_counter()
        try:
            if use_get:
                r = await client.get(url)
            else:
                r = await client.post(url, json=payload)
            r.raise_for_status()
        except Exception:
            results.append(None)
            return
        results.append(time.perf_counter() - t0)


def percentile(sorted_ms, p):
    """nearest-rank 法：P95 = 排序后第 ceil(n*0.95) 个"""
    idx = max(0, math.ceil(len(sorted_ms) * p / 100) - 1)
    return sorted_ms[min(idx, len(sorted_ms) - 1)]


async def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8001/chat")
    ap.add_argument("--question", default="什么是死锁")
    ap.add_argument("-n", type=int, default=50)
    ap.add_argument("-c", type=int, default=5)
    ap.add_argument("--vary-kw", action="store_true",
                    help="每个请求用不同关键词（URL 里的 {i} 会被替换为序号，模拟缓存全 miss）")
    args = ap.parse_args()

    payload = {"message": args.question, "history": []}
    use_get = "?" in args.url

    if args.vary_kw:
        urls = [args.url.replace("{i}", f"miss{i}") for i in range(args.n)]
    else:
        urls = [args.url] * args.n

    sem = asyncio.Semaphore(args.c)
    results = []
    async with httpx.AsyncClient(timeout=httpx.Timeout(120.0)) as client:
        tasks = [worker(client, u, payload, use_get, results, sem)
                 for u in urls]
        t_start = time.perf_counter()
        await asyncio.gather(*tasks)
        total = time.perf_counter() - t_start

    ok = sorted(r * 1000 for r in results if r is not None)
    fail = len(results) - len(ok)
    if not ok:
        print("全部失败：请确认 server 已启动、URL 正确")
        return

    print(f"URL   : {args.url} ({'GET' if use_get else 'POST'})")
    print(f"请求  : 共 {args.n}  成功 {len(ok)}  失败 {fail}  并发 {args.c}")
    print(f"吞吐  : {len(ok) / total:.2f} req/s   (总耗时 {total:.2f}s)")
    print(f"P50   : {percentile(ok, 50):.0f} ms")
    print(f"P95   : {percentile(ok, 95):.0f} ms")
    print(f"P99   : {percentile(ok, 99):.0f} ms")
    print(f"min/max: {ok[0]:.0f} ms / {ok[-1]:.0f} ms")


if __name__ == "__main__":
    asyncio.run(main())
