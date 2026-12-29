# LLM Inference Lab · 从一张 A100 到第一次对话

在学校提供的单张 **A100 SXM4 80GB** 上，用 CUDA 12.4 编译 llama.cpp，运行 Qwen4-35B-A3B 的 Q8_0 三分片模型。在 Mac 上通过 SSH 隧道打开了内置聊天页面，也用 curl 收到了第一条中文回答。

| 这次测了什么 | 结果 | 怎么读 |
| --- | ---: | --- |
| 第一次中文对话 | **111.09 Token/s** | 单请求，生成 512 个 Token 时触达上限，含推理文本 |
| 启动期间显存快照 | **35.89 GiB** | 设备合计 36,751 MiB，未测峰值 |
| 4096 阶 FP32 矩阵乘法 | **23.16 倍** | A100 与本机 24 线程 CPU 的中位耗时之比，输入已在目标设备 |
| 16384 阶 BF16 矩阵乘法 | **267.49 TFLOPS** | 约 30 秒的独立实验，曾观察到 401 W、61°C |

[当天实验日志](docs/day-01.md) · [部署与排障](deployment/README.md) · [实测数据和计算过程](benchmarks/README.md) · [释放前检查](docs/release.md)

## 一条回答经过哪些环节

```text
Mac 浏览器 → 本机 18080 → SSH 隧道 → 服务器回环地址 8080
                                             ↓
                                  llama-server · 单并发
                                             ↓
                            Qwen4 · CUDA · A100 80GB
```

本次只跑通了文本。API 用 curl 验证，网页用浏览器验证。Go 客户端、多用户吞吐和 Agent 工具调用留给后续实验。

## 按问题复习

| 我想知道 | 从这里读 |
| --- | --- |
| 为什么显存只用了 1 MiB，利用率却显示 32%？ | [01 · 看懂 nvidia-smi](docs/01-gpu.md) |
| 128G 的硬盘为什么只看到了 32G？ | [02 · 分区和文件系统](docs/02-storage.md) |
| PyTorch 能用 GPU，还要装 nvcc 吗？ | [03 · 环境与张量](docs/03-python.md) |
| 量化怎样节省显存？ | [04 · 权重估算](docs/04-weights.md) |
| 49 GB 模型、35.89 GiB 显存、111 Token/s 怎么联系起来？ | [05 · 从权重到 Token](docs/05-inference.md) |
| 接入工具之后，怎么判断 Agent 做得好不好？ | [06 · 从推理到 Agent](docs/06-agent.md) |

## 下次拿到机器

新实例从[环境检查](docs/03-python.md)和[部署步骤](deployment/README.md)开始。保留了模型和编译产物的 Linux 实例可以在仓库根目录运行下列两条命令。第一条在无 GPU 时也能校验文件。第二条需要 GPU，会占用当前终端。

```bash
bash deployment/verify.sh
bash deployment/serve.sh
```

释放实例后，在只有 Python 3 的电脑上仍能复习本次数据。

```bash
python3 experiments/weights.py 35
python3 benchmarks/report.py
```

估算器只计算假定统一位宽的权重。报告读取已保存的实测值，不需要联网或安装 PyTorch。

仓库只收录实验笔记、复现用代码和脱敏数值。没有模型权重、个人连接信息、原始对话或实例备份。
