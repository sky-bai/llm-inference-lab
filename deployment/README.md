# 一张 A100 上的 Qwen4 文本服务

**复现目标**　Ubuntu 22.04 x86_64，已有可工作的 NVIDIA 驱动，模型放在 `~/models/qwen4`，源码位于 `~/llama.cpp`。本页将当天命令整理成可重跑的步骤。下文的仓库根目录指 llm-inference-lab。实例上没有仓库时，可以只复制 deployment 目录到工作目录。

## 1 · 编译前检查

下载、校验和显式指定架构的编译无需执行 GPU 推理。检查目标盘剩余空间，为约 49 GB 权重之外的依赖和构建目录另留余量。

```bash
df -Th "$HOME"
which git gcc g++ cmake nvcc
```

在有管理权限的 Ubuntu 终端安装缺少的构建工具。已有驱动时按 [NVIDIA CUDA 12.4 安装指南](https://docs.nvidia.com/cuda/archive/12.4.1/cuda-installation-guide-linux/index.html)配置匹配的 CUDA APT 仓库。当天使用 cuda-keyring。以下命令假设仓库已配置，且 apt update 成功。

```bash
apt install git cmake build-essential libcurl4-openssl-dev libssl-dev aria2
apt install --no-install-recommends cuda-toolkit-12-4
```

下载 libcufft-dev 时曾降至 150 kB/s。测试 developer.download.nvidia.cn 同一软件包的前 10 MiB 时约 21 MB/s。备份配置后只更换 NVIDIA 仓库域名，保留 signed-by，更新索引再继续安装。短时测速不能代表整个下载过程。

```bash
export PATH=/usr/local/cuda-12.4/bin:$PATH
nvcc --version
```

当时为 V12.4.131。新窗口若找不到 nvcc，重新设置 PATH。

## 2 · 固定源码版本

首选 [llama.cpp 上游标签 b13793](https://github.com/ggml-org/llama.cpp/releases/tag/b13793)。当天访问 GitHub 超时，改用第三方 GitCode 镜像。下面两个来源**任选一个**，只克隆到新的目录。

```bash
git clone --depth 1 --branch b13793 https://github.com/ggml-org/llama.cpp.git ~/llama.cpp
```

当时使用的备用来源如下。

```bash
git clone --depth 1 --branch b13793 https://gitcode.com/GitHub_Trending/ll/llama.cpp.git ~/llama.cpp
```

```bash
git -C ~/llama.cpp rev-parse HEAD
git -C ~/llama.cpp status --short
```

第一条必须与[上游提交](https://github.com/ggml-org/llama.cpp/commit/e7cf044795a45a80a7882f2399a462ab7135e521)完整匹配，第二条在新克隆时应为空。固定标签出现 detached HEAD 属正常现象。版本不符或存在不明改动时先查原因。

```text
e7cf044795a45a80a7882f2399a462ab7135e521
```

```bash
cmake -S ~/llama.cpp -B ~/llama.cpp/build -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=80 -DCMAKE_BUILD_TYPE=Release
cmake --build ~/llama.cpp/build --target llama-server llama-cli -j 12
```

80 是 A100 的计算能力 8.0。12 是本次选用的构建并行度，内存紧张可调小。CXX 表示编译 C++ 源文件，CUDA object 表示编译 CUDA 相关代码。

## 3 · 下载与校验

[魔搭文件列表](https://modelscope.cn/models/ggml-org/Qwen4-35B-A3B-GGUF/files) · [本次 SHA-256](SHA256SUMS)

| 分片 | 字节数 | 当天经过 |
| --- | ---: | --- |
| 00001 | 10,948,032 | curl 完成 |
| 00002 | 42,619,392,576 | 多连接下载，中途曾超时 |
| 00003 | 6,373,625,248 | 从 aria2-test 子目录移回同一目录 |
| 合计 | 49,003,965,856 | 三个完整摘要均一致 |

下面是整理后的 aria2 下载方式。已有完整文件时跳过对应分片。恢复中断任务时保留同一目录、文件名和 .aria2 进度文件。避免两个进程写同一文件。master 可能更新，必须使用清单核对。

```bash
mkdir -p ~/models/qwen4
base=https://modelscope.cn/models/ggml-org/Qwen4-35B-A3B-GGUF/resolve/master
```

```bash
for part in 00001 00002 00003; do
  file="Qwen4-35B-A3B-Q8_0-$part-of-00003.gguf"
  aria2c -c -x 8 -s 8 -k 16M --max-tries=8 --retry-wait=5 \
    --file-allocation=none --auto-file-renaming=false \
    -d "$HOME/models/qwen4" -o "$file" "$base/$file" || break
done
```

回到仓库根目录。若使用自定义模型目录，先导出 MODEL_DIR 的绝对路径。校验需要读取约 49 GB，最大分片可能几分钟都没有新输出。等待三行 OK，任一失败都先停下核对。

```bash
bash deployment/verify.sh
```

## 4 · 启动和验收

现在挂载 GPU。检查编译产物和 CUDA 设备，当天看到提交 e7cf044 和 A100。

```bash
~/llama.cpp/build/bin/llama-server --version
~/llama.cpp/build/bin/llama-server --list-devices
```

在仓库根目录启动[前台服务](serve.sh)。只指定第一片，加载器查找另两片。脚本指定全部可卸载层、32768 上下文、1 个并发槽和回环地址 8080，不对公网监听。

```bash
bash deployment/serve.sh
```

**另一个服务器终端**先检查健康状态。若返回 Loading model，继续等待。出现 ok 后，在仓库根目录运行[文本测试](chat.sh)。

```bash
curl -sS http://127.0.0.1:8080/health
bash deployment/chat.sh
```

第一次请求以 length 结束，消耗了 512 个输出 Token。若想获得完整回答，可以提高请求中的 max_tokens 或缩短问题。脚本只打印可见回答和统计。更多参数见[该版接口文档](https://github.com/ggml-org/llama.cpp/blob/b13793/tools/server/README.md)。

## 5 · 从 Mac 打开网页

服务器上普通 curl 请求首页得到 415。该版的[静态资源处理代码](https://github.com/ggml-org/llama.cpp/blob/b13793/tools/server/server-http.cpp#L512-L525)在启用 gzip 时检查 Accept-Encoding。下面的请求得到 200 和 text/html，之前的聊天 API 也正常。

```bash
curl --compressed -sS -o /dev/null -w 'HTTP %{http_code} %{content_type}\n' http://127.0.0.1:8080/
```

**在 Mac 本机**打开新终端。把三个占位值换成本人平台提供的 SSH 登录信息，保持模型端口只监听回环地址。

```bash
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:18080:127.0.0.1:8080 -p SSH_PORT USER_NAME@SSH_HOST
```

`-N` 只做转发，登录成功后通常没有提示符。保持窗口打开，在 Mac 访问 [内置聊天页面](http://127.0.0.1:18080/)。若提示 Address already in use，先检查当前终端是否在 Mac，再检查本地端口。修改左侧 18080 时同步修改浏览器地址，保留右侧的服务端口。

[实测数据](../benchmarks/README.md) · [释放前检查](../docs/release.md)
