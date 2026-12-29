#!/usr/bin/env bash
# 复现第一次非流式请求。只显示回答和统计，隐藏推理文本。
set -euo pipefail
curl -fsS --max-time 180 -H 'Content-Type: application/json' \
    --data-binary @- http://127.0.0.1:8080/v1/chat/completions <<'JSON' | python3 -c '
import json, sys
r = json.load(sys.stdin)
choice = r["choices"][0]
print(choice["message"].get("content") or "本次没有可见回答")
print("结束原因", choice.get("finish_reason"))
print("Token 用量", r.get("usage"))
print("生成速度 (Token/s)", r.get("timings", {}).get("predicted_per_second"))
'
{
  "messages": [{"role":"user","content":"你好，这是我第一次在A100上部署大模型，请用中文简单介绍一下你自己。"}],
  "max_tokens": 512
}
JSON
