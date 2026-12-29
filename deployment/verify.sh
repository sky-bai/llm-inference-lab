#!/usr/bin/env bash
# 在 Linux 上校验本次使用的三个模型分片。
set -euo pipefail
manifest="$(cd "$(dirname "$0")" && pwd)/SHA256SUMS"
cd "${MODEL_DIR:-$HOME/models/qwen4}"
while read -r digest file; do
    if [[ -e "$file.aria2" ]]; then
        echo "检测到续传文件，请先确认下载状态：$file.aria2" >&2
        exit 1
    fi
done < "$manifest"
sha256sum -c "$manifest"
