"""只依赖标准库，离线复算当天的脱敏记录。"""
import json
from pathlib import Path


def summarize(data):
    t = data["chat"]["timings"]
    fp32 = data["fp32"]
    return {
        "启动期间显存 (GiB)": data["startup"]["used_mib"] / 1024,
        "输入处理 (Token/s)": t["prompt_n"] * 1000 / t["prompt_ms"],
        "本次生成间隔口径 (Token/s)": (t["predicted_n"] - 1) * 1000 / t["predicted_ms"],
        "服务端两阶段合计 (s)": (t["prompt_ms"] + t["predicted_ms"]) / 1000,
        "FP32 耗时比 (CPU / GPU)": fp32["cpu_median_ms"] / fp32["gpu_median_ms"],
        "FP32 峰值占比 (%)": fp32["gpu_tflops"] / 19.5 * 100,
        "BF16 峰值占比 (%)": data["bf16"]["gpu_tflops"] / 312 * 100,
    }


if __name__ == "__main__":
    data = json.loads(Path(__file__).with_name("a100.json").read_text(encoding="utf-8"))
    for label, value in summarize(data).items():
        print(f"{label}  {value:.2f}")
