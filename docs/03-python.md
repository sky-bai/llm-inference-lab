# 03 · 从找不到 torch 到 A100 上的第一个张量

三项检查各有用途。驱动让系统识别 GPU，PyTorch 提供 Python 张量接口，CUDA Toolkit 里的 nvcc 用于编译 llama.cpp 的 CUDA 代码。当天先跑通了 PyTorch，随后才装 Toolkit。单独运行编译好的 llama-server 无需激活这个 Python 环境。

## 确认解释器

```bash
python3 --version
python3 -c "import torch; print(torch.__version__)"
```

系统 Python 是 3.10.12。第一次导入得到 `ModuleNotFoundError: No module named 'torch'`。随后创建虚拟环境又遇到 `ensurepip is not available`。

## Ubuntu 22.04 补齐 venv

以下 apt 命令在有管理权限的终端执行。当天配置的 Ubuntu 镜像对该实例返回 HTTP 403，导致 apt 无法获取签名索引。先备份并检查本机软件源，换到可用的 Ubuntu 官方归档地址，保留签名校验。不要照抄其他发行版的源或覆盖已有安全更新配置。

```bash
apt update
apt install python3.10-venv
```

重建前确认目录是本次创建的环境。成功时没有输出也正常。

```bash
python3 -m venv ~/a100-env
source ~/a100-env/bin/activate
```

```bash
which python
python -m pip --version
```

两条输出都应指向 a100-env。另开窗口后，可直接用 `~/a100-env/bin/python`。

## 安装 PyTorch，实测 CUDA 运算

当天中科大 PyPI 镜像的分段请求返回 206，10 MiB 样本约 4.22 MB/s。下方是按当天版本整理的安装示例，适用于本次 Linux x86_64 环境。重建时可查 [PyTorch 历史版本](https://pytorch.org/get-started/previous-versions/)。

```bash
python -m pip install torch==2.6.0 --index-url https://mirrors.ustc.edu.cn/pypi/simple
python -c 'import torch; print(torch.__version__, torch.version.cuda, torch.cuda.is_available())'
```

当天装入 torch 2.6.0 和 nvidia-cuda-runtime-cu12 12.4.127，CUDA 可用性为 True。接下来需要挂载 GPU。

```bash
python - <<'PY'
import torch
x = torch.tensor([[1, 2, 3], [4, 5, 6]])
print(x.shape, x.dtype, x.device)
y = x.to("cuda:0")
print(y * 2)
PY
```

```text
torch.Size([2, 3]) torch.int64 cpu
tensor([[ 2,  4,  6],
        [ 8, 10, 12]], device='cuda:0')
```

`shape` 表示两行三列，`dtype` 是存储类型，`device` 是数据所在的设备。`y * 2` 将每个元素翻倍。后面的性能实验用 `torch.mm(a, b)` 把行和列配对相乘再求和。

## 第一眼看到权重

我们初始化了一个输入、一个输出的线性层。它的形式是 `y = w × x + b`。当时打印的权重约为 0.1117，偏置约为 -0.4025。重新初始化时数值可能改变。`requires_grad=True` 允许求梯度，当天尚未执行训练循环。

[Python venv](https://docs.python.org/3.10/library/venv.html) · [下一课 · 权重估算](04-weights.md) · [CUDA 编译](../deployment/README.md)
