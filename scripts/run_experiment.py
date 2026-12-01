#!/usr/bin/env python3
"""Run prompting-strategy evaluation on DeepSeek API with resumable logging."""

import concurrent.futures
import json
import os
import re
import threading
import time
import urllib.error
import urllib.request
from pathlib import Path

ROOT = Path("/Users/yaoyao/prompt-paper")
BENCHMARK_PATH = ROOT / "data" / "benchmark.json"
RAW_OUT = ROOT / "results" / "raw_runs.jsonl"
API_URL = "https://api.deepseek.com/chat/completions"
MODEL = "deepseek-chat"

FEW_SHOT_EXAMPLES = """Example 1:
Question: A store sells apples for $3 each. If you buy 4 apples and pay with a $20 bill, how much change in dollars do you receive? Give only the integer number.
FINAL: 8

Example 2:
Question: Three runners X, Y, Z finish a race. X finishes before Y, and Z finishes after Y. Who finishes first? Answer with a single capital letter.
FINAL: X

Example 3:
Question: Start with n = 2. For i = 1, 2, 3, replace n with n + i. What is the final value of n? Give only the integer number.
FINAL: 8
"""


def load_api_key() -> str:
    if os.environ.get("DEEPSEEK_API_KEY"):
        return os.environ["DEEPSEEK_API_KEY"].strip()
    for env_path in [ROOT / ".env", Path("/Users/yaoyao/.hermes/.env")]:
        if env_path.exists():
            for line in env_path.read_text(encoding="utf-8", errors="ignore").splitlines():
                line = line.strip()
                if line.startswith("DEEPSEEK_API_KEY="):
                    val = line.split("=", 1)[1].strip().strip('"').strip("'")
                    if val:
                        return val
    raise RuntimeError("DEEPSEEK_API_KEY not found in environment or .env files")


def build_messages(strategy: str, question: str):
    if strategy == "zero_shot":
        return [
            {
                "role": "system",
                "content": (
                    "You are a concise assistant. Do NOT show any reasoning, explanation, or intermediate steps. "
                    "Output ONLY a single line in the exact format: FINAL: <answer>"
                ),
            },
            {"role": "user", "content": f"Question: {question}"},
        ]
    elif strategy == "few_shot":
        return [
            {
                "role": "system",
                "content": (
                    "You are a concise assistant. Follow the exact format of the examples. "
                    "Do NOT show any reasoning or intermediate steps. Output ONLY: FINAL: <answer>"
                ),
            },
            {
                "role": "user",
                "content": f"{FEW_SHOT_EXAMPLES}\nNow solve:\nQuestion: {question}",
            },
        ]
    elif strategy in ("cot", "self_consistency"):
        return [
            {
                "role": "system",
                "content": (
                    "You are a careful analytical problem solver. Think step by step and verify your work. "
                    "On the very last line of your response, output the final answer in the exact format: "
                    "FINAL: <answer>"
                ),
            },
            {
                "role": "user",
                "content": f"Question: {question}\nLet's think step by step.",
            },
        ]
    else:
        raise ValueError(f"Unknown strategy: {strategy}")


def extract_answer(text: str) -> str:
    if not text:
        return ""
    matches = re.findall(r"FINAL\s*:\s*([^\n\r]+)", text, flags=re.IGNORECASE)
    raw = matches[-1].strip() if matches else text.strip().splitlines()[-1].strip()
    # Clean markdown bolding, trailing punctuation, dollar/percent signs, commas in numbers
    raw = re.sub(r"[*`\"'<>]", "", raw).strip()
    raw = re.sub(r"[\.\!\?,;:]+$", "", raw).strip()
    raw = raw.lstrip("$").rstrip("%").strip()
    # If it looks like a number with commas (e.g., 1,200), remove commas
    if re.fullmatch(r"-?\d{1,3}(,\d{3})+(\.0+)?", raw):
        raw = raw.replace(",", "")
    if re.fullmatch(r"-?\d+\.0+", raw):
        raw = raw.split(".")[0]
    # If trailing unit word after number (e.g. "672 dollars"), extract leading token
    m_num = re.match(r"^(-?\d+)(?:\s+[a-zA-Z%]+)?$", raw)
    if m_num:
        raw = m_num.group(1)
    return raw


def call_deepseek(api_key: str, messages, temperature: float, max_tokens: int):
    payload = json.dumps({
        "model": MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }).encode("utf-8")

    headers = {
        "Content-Type": "application/json",
        "Authorization": f"Bearer {api_key}",
    }

    last_err = None
    for attempt in range(4):
        req = urllib.request.Request(API_URL, data=payload, headers=headers, method="POST")
        t0 = time.perf_counter()
        try:
            with urllib.request.urlopen(req, timeout=90) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            latency = time.perf_counter() - t0
            choice = body["choices"][0]["message"]["content"]
            usage = body.get("usage", {})
            return {
                "content": choice,
                "latency_sec": round(latency, 4),
                "prompt_tokens": usage.get("prompt_tokens", 0),
                "completion_tokens": usage.get("completion_tokens", 0),
                "total_tokens": usage.get("total_tokens", 0),
                "model_returned": body.get("model", MODEL),
            }
        except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, json.JSONDecodeError) as e:
            last_err = str(e)
            time.sleep(1.5 * (attempt + 1))
    raise RuntimeError(f"API call failed after retries: {last_err}")


def main():
    api_key = load_api_key()
    items = json.loads(BENCHMARK_PATH.read_text(encoding="utf-8"))
    RAW_OUT.parent.mkdir(parents=True, exist_ok=True)

    done_keys = set()
    if RAW_OUT.exists():
        for line in RAW_OUT.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            rec = json.loads(line)
            done_keys.add((rec["id"], rec["strategy"], rec["sample_idx"]))

    # Build task list
    # zero_shot: k=1, temp=0.0, max_tokens=32
    # few_shot: k=1, temp=0.0, max_tokens=32
    # cot: k=1, temp=0.0, max_tokens=1024
    # self_consistency: k=3, temp=0.7, max_tokens=1024
    plan = [
        ("zero_shot", 1, 0.0, 32),
        ("few_shot", 1, 0.0, 32),
        ("cot", 1, 0.0, 1024),
        ("self_consistency", 3, 0.7, 1024),
    ]

    tasks = []
    for item in items:
        for strat, k, temp, max_tok in plan:
            for s_idx in range(k):
                key = (item["id"], strat, s_idx)
                if key not in done_keys:
                    tasks.append((item, strat, s_idx, temp, max_tok))

    print(f"Total benchmark items: {len(items)} | Remaining API calls: {len(tasks)} | Already done: {len(done_keys)}")
    if not tasks:
        print("All tasks already completed!")
        return

    lock = threading.Lock()
    completed = 0
    t_start = time.perf_counter()

    def run_one(task):
        nonlocal completed
        item, strat, s_idx, temp, max_tok = task
        msgs = build_messages(strat, item["question"])
        res = call_deepseek(api_key, msgs, temp, max_tok)
        pred = extract_answer(res["content"])
        correct = pred.strip().lower() == item["answer"].strip().lower()
        record = {
            "id": item["id"],
            "category": item["category"],
            "strategy": strat,
            "sample_idx": s_idx,
            "temperature": temp,
            "ground_truth": item["answer"],
            "predicted": pred,
            "correct": correct,
            "latency_sec": res["latency_sec"],
            "prompt_tokens": res["prompt_tokens"],
            "completion_tokens": res["completion_tokens"],
            "total_tokens": res["total_tokens"],
            "model_returned": res["model_returned"],
            "raw_response": res["content"],
        }
        with lock:
            with RAW_OUT.open("a", encoding="utf-8") as f:
                f.write(json.dumps(record, ensure_ascii=False) + "\n")
            completed += 1
            if completed % 20 == 0 or completed == len(tasks):
                elapsed = time.perf_counter() - t_start
                print(f"[{completed}/{len(tasks)}] elapsed={elapsed:.1f}s | last={item['id']} {strat}#{s_idx} correct={correct} ({pred} vs {item['answer']})", flush=True)

    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(run_one, t) for t in tasks]
        for fut in concurrent.futures.as_completed(futs):
            fut.result()

    print(f"Finished all {len(tasks)} calls in {time.perf_counter() - t_start:.1f}s!")


if __name__ == "__main__":
    main()
