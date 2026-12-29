"""复现当天两种不同的矩阵实验。只在获准独占计算资源时运行。"""
import argparse
import statistics
import time


def median_ms(torch, a, b, trials):
    out = torch.empty_like(a)
    torch.mm(a, b, out=out)
    if a.is_cuda:
        torch.cuda.synchronize()

    times = []
    for _ in range(trials):
        start = time.perf_counter()
        torch.mm(a, b, out=out)
        if a.is_cuda:
            torch.cuda.synchronize()
        times.append((time.perf_counter() - start) * 1000)
    return statistics.median(times)


def compare_fp32(torch):
    torch.backends.cuda.matmul.allow_tf32 = False
    n = 4096
    a = torch.randn(n, n, dtype=torch.float32)
    b = torch.randn_like(a)
    ga, gb = a.cuda(), b.cuda()
    print("CPU 计算线程数", torch.get_num_threads())
    cpu = median_ms(torch, a, b, 5)
    gpu = median_ms(torch, ga, gb, 20)
    for name, ms in (("CPU", cpu), ("GPU", gpu)):
        print(f"{name}  {ms:.3f} ms  {2 * n**3 / (ms * 1e9):.3f} TFLOPS")
    print(f"CPU / GPU 耗时比  {cpu / gpu:.2f}")


def sustained_bf16(torch):
    if not torch.cuda.is_bf16_supported():
        raise SystemExit("当前设备不支持本实验需要的 BF16")
    n = 16384
    a = torch.randn(n, n, device="cuda", dtype=torch.bfloat16)
    b, out = torch.randn_like(a), torch.empty_like(a)
    torch.mm(a, b, out=out)
    torch.cuda.synchronize()
    count = 0
    start = time.perf_counter()
    while time.perf_counter() - start < 30:
        torch.mm(a, b, out=out)
        torch.cuda.synchronize()
        count += 1
    elapsed = time.perf_counter() - start
    print(f"{count} 次  {elapsed:.3f} s  {2 * n**3 * count / elapsed / 1e12:.2f} TFLOPS")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=["fp32", "bf16"])
    args = parser.parse_args()
    import torch

    if not torch.cuda.is_available():
        raise SystemExit("当前 PyTorch 无法访问 CUDA 设备")
    print(torch.cuda.get_device_name(0), flush=True)
    if args.mode == "fp32":
        compare_fp32(torch)
    else:
        sustained_bf16(torch)


if __name__ == "__main__":
    main()
