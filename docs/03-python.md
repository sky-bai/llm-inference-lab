# 03 · 驱动正常，为什么找不到 torch？

本课前两步无需 GPU。从同一个 Linux 终端开始，每次确认上一步的结果再继续。

## 已执行 · 查看当前解释器

```bash
python3 --version
python3 -c "import torch; print(torch.__version__)"
```

本次得到 Python 3.10.12，随后遇到以下报错。

```text
ModuleNotFoundError: No module named 'torch'
```

这表示当前解释器在它的模块搜索路径中找不到 torch。其他虚拟环境里有没有安装，还不能下结论。此时重装显卡驱动没有依据。

## 下一步 · 创建独立环境，待验证

在实例上使用自己的用户目录。若已有同名环境，先核对用途，避免改动原环境。

```bash
python3 -m venv ~/a100-env
```

venv 给项目分配独立的 Python 包目录。创建成功时通常没有输出。如果提示缺少 ensurepip，先保留完整报错，确认系统的 venv 组件是否可用。

## 验证 · 找到安装目标

```bash
~/a100-env/bin/python -c "import sys; print(sys.executable); print(sys.prefix != sys.base_prefix)"
~/a100-env/bin/python -m pip --version
```

第一条应显示 a100-env 下的解释器路径和 True。第二条显示 pip 所属的路径。用指定解释器运行 -m pip 可以避免把包装进另一个环境。新环境默认不包含 PyTorch。

## 后续 · 安装后再验证 GPU

先根据驱动、解释器和[官方安装选择器](https://pytorch.org/get-started/locally/)选择兼容的 PyTorch 构建。挂载 GPU、装好依赖后再做下一项。本次还未安装，也未运行下面的测试。

```bash
~/a100-env/bin/python -c "import torch; print(torch.__version__, torch.version.cuda, torch.cuda.is_available())"
```

依次读出 PyTorch 版本、构建所用 CUDA 版本和当前能否访问 CUDA。最后一项为 True 时，再尝试实际分配 GPU 张量。

```bash
~/a100-env/bin/python -c "import torch; x = torch.tensor([2, 3], device='cuda'); print(x.device, (x*x).sum().item())"
```

预期设备为 cuda:0，结果为 13。这一步验证了实际计算，还未涉及模型推理。

**自测**　为什么 nvidia-smi 正常仍可能无法运行张量计算？驱动、Python 包和运行时各自都要可用，任何一层失败都会影响上层实验。

[Python 3.10 venv 文档](https://docs.python.org/3.10/library/venv.html) · [下一课 · 权重估算](04-weights.md)
