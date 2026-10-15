import argparse
import os
import sys
import time


def main():
    parser = argparse.ArgumentParser(
        description="Allocate, touch and hold memory."
    )
    parser.add_argument("--mib", type=int, default=400)
    parser.add_argument("--block-mib", type=int, default=10)
    parser.add_argument("--hold-seconds", type=int, default=5)
    args = parser.parse_args()

    if not 1 <= args.mib <= 1024:
        parser.error("--mib must be between 1 and 1024")
    if not 1 <= args.block_mib <= args.mib:
        parser.error("--block-mib must be between 1 and --mib")
    if not 0 <= args.hold_seconds <= 60:
        parser.error("--hold-seconds must be between 0 and 60")

    mib = 1024 * 1024
    target = args.mib * mib
    block_size = args.block_mib * mib
    page_size = os.sysconf("SC_PAGE_SIZE")
    blocks = []
    allocated = 0
    started = time.monotonic()

    print(
        f"START pid={os.getpid()} target_mib={args.mib}",
        flush=True,
    )

    try:
        while allocated < target:
            size = min(block_size, target - allocated)
            block = bytearray(size)

            for offset in range(0, size, page_size):
                block[offset] = 1

            blocks.append(block)
            allocated += size
            print(
                f"PROGRESS allocated_mib={allocated / mib:.1f}",
                flush=True,
            )
            time.sleep(0.1)

        print(f"HOLD seconds={args.hold_seconds}", flush=True)
        time.sleep(args.hold_seconds)
        print(
            f"COMPLETE elapsed_seconds={time.monotonic() - started:.3f}",
            flush=True,
        )
        return 0

    except MemoryError:
        print("ERROR allocation failed: MemoryError", file=sys.stderr, flush=True)
        return 2


if __name__ == "__main__":
    sys.exit(main())
