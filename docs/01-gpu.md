# 01 · 读懂 A100 的第一张快照

检查时需要挂载 GPU。在计算实例的终端执行。

```bash
nvidia-smi
```

## 怎么读这张表

| 字段 | 本次值 | 能读出的信息 |
| --- | --- | --- |
| Name | NVIDIA A100-SXM4-80GB | A100 是型号，SXM4 是模块规格，80GB 是显存规格 |
| Driver Version | 550.163.01 | 当前 NVIDIA 驱动版本 |
| CUDA Version | 12.4 | 驱动报告支持的 CUDA 版本，不能单凭这一栏确认 Toolkit 或 PyTorch 的版本 |
| Memory-Usage | 1 MiB / 81920 MiB | 已用显存与总显存，81920 MiB 等于 80 GiB |
| GPU-Util | 32% | 最近采样窗口中，有计算内核在执行的时间占比 |
| Temp / Pwr | 34°C，60 W / 400 W | 当时温度、功耗和功耗上限 |
| Perf | P0 | 性能状态，P0 并不代表负载达到 100% |
| MIG | Disabled | GPU 未启用多实例分区，无法据此判断整机是否独占 |
| Processes | No running processes found | 查询时未列出 GPU 进程 |

## 实验 · 32% 究竟是什么

利用率看一段时间，进程列表和显存显示的是查询时的状态。它们可以同时出现。单张截图无法确定刚才执行了哪个任务，也无法证明其他人在使用这张卡。

```bash
watch -n 1 nvidia-smi
```

观察约 10 秒，按 Ctrl+C 退出。下次在模型加载完成后、生成回答时各观察一次，填入[实测记录](../benchmarks/README.md)。比较三组数据时，保留采样时间和采样间隔。

## 从磁盘到 GPU

```text
磁盘上的权重文件 → 加载器读入或映射 → GPU 显存中的权重和缓存
                                              ↓
                                     GPU 执行计算并生成输出
```

磁盘决定能否保存下载文件，系统内存承载进程和加载缓冲，显存容纳本次放到 GPU 上的数据。具体加载方式决定了三者的峰值，无需假定系统内存始终保留一份完整权重。

**自测**　模型加载后暂时没人提问，显存可能很高、利用率却很低吗？可以。权重可以留在显存中等待下一次请求。

[查阅 NVIDIA 字段定义](https://docs.nvidia.com/deploy/nvidia-smi/index.html) · [下一课 · 磁盘](02-storage.md)
