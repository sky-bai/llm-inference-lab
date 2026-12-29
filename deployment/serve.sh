#!/usr/bin/env bash
# 启动前在另一时刻校验一次文件，避免每次启动都重读 49 GB。
set -euo pipefail
server="${LLAMA_SERVER:-$HOME/llama.cpp/build/bin/llama-server}"
model_dir="${MODEL_DIR:-$HOME/models/qwen4}"
if [[ ! -x "$server" ]]; then
    echo "找不到可执行文件：$server" >&2
    exit 1
fi
for part in 00001 00002 00003; do
    file="$model_dir/Qwen4-35B-A3B-Q8_0-$part-of-00003.gguf"
    if [[ ! -s "$file" || -e "$file.aria2" ]]; then
        echo "分片缺失、为空或下载未结束：$file" >&2
        exit 1
    fi
done
exec "$server" \
    -m "$model_dir/Qwen4-35B-A3B-Q8_0-00001-of-00003.gguf" \
    -ngl all -c 32768 -np 1 --host 127.0.0.1 --port 8080
