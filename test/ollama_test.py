"""测试 Ollama OpenAI 兼容 API — qwen3.5:0.8b"""
import os
import sys
import requests
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv('OLLAMA_BASE_URL', 'http://10.255.248.28:11434/v1')
MODEL = 'llama3.1:70b'

# 1. 检查服务是否在运行
print(f"[1/3] 检查 Ollama 服务...")
r = requests.get(f"{BASE_URL}/models", timeout=10)
r.raise_for_status()
models = [m["id"] for m in r.json()["data"]]
print(f"  OK 服务正常, 可用模型: {models}")

if MODEL not in models:
    print(f"  注意: 模型 {MODEL} 不在列表中, 首次调用会自动加载")

# 2. 调用 chat/completions
print(f"\n[2/3] 调用 {MODEL} chat/completions ...")
payload = {
    "model": MODEL,
    "messages": [
        {"role": "user", "content": "请你用一句话回复：我已成功连接"}
    ],
    "stream": False
}
r = requests.post(f"{BASE_URL}/chat/completions", json=payload, timeout=120)
r.raise_for_status()
body = r.json()
reply = body["choices"][0]["message"]["content"]
print(f"  OK 模型回复: {reply}")

# 3. 统计 token 消耗
usage = body.get("usage", {})
if usage:
    print(f"\n[3/3] Token 消耗:")
    print(f"  prompt_tokens:     {usage.get('prompt_tokens', 'N/A')}")
    print(f"  completion_tokens: {usage.get('completion_tokens', 'N/A')}")
    print(f"  total_tokens:      {usage.get('total_tokens', 'N/A')}")
else:
    print(f"\n[3/3] Token 消耗: 无 usage 信息")

print(f"\n测试通过!")
