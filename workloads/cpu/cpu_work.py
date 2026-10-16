import argparse
import time


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--iterations", type=int, default=50_000_000)
    args = parser.parse_args()

    if args.iterations <= 0:
        parser.error("--iterations must be greater than 0")

    print(f"iterations={args.iterations}", flush=True)

    value = 1
    start = time.monotonic()

    for i in range(args.iterations):
        value = (value * 1664525 + i + 1013904223) & 0xFFFFFFFF

    elapsed = time.monotonic() - start

    print(f"checksum={value}", flush=True)
    print(f"elapsed_seconds={elapsed:.6f}", flush=True)


if __name__ == "__main__":
    main()