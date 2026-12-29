"""估算紧密打包的同一位宽权重，不含缓存、元数据和运行时开销。"""

import argparse
import math


def weight_sizes(billions: float, bits: int):
    if not math.isfinite(billions) or billions <= 0 or bits <= 0:
        raise ValueError("参数量和位宽必须为有限正数")
    gb = billions * bits / 8
    return gb, gb * 1_000_000_000 / (1024 ** 3)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("billions", type=float, help="参数量，单位为十亿，如 7、32、70")
    args = parser.parse_args()
    if not math.isfinite(args.billions) or args.billions <= 0:
        parser.error("参数量必须为有限正数")
    print(f"{args.billions:g}B 参数 · 仅估算权重")
    print(" bits          GB         GiB")
    for bits in (16, 8, 4):
        gb, gib = weight_sizes(args.billions, bits)
        print(f"{bits:5d} {gb:11.2f} {gib:11.2f}")


if __name__ == "__main__":
    main()
