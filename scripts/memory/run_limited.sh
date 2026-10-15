#!/usr/bin/env bash
set -euo pipefail

# Luon chay tu thu muc goc cua repo.
repo_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)"
cd "$repo_dir"

workload="$repo_dir/workloads/memory/memory_work.py"
if [[ ! -f "$workload" ]]; then
  echo "Khong tim thay workload: $workload" >&2
  exit 1
fi

# Xac thuc truoc khi bat dau thi nghiem.
sudo -v

run_id="$(date +%Y%m%d-%H%M%S)-memory-limited-$$"
unit="phong-$run_id"
out_dir="$repo_dir/results/raw/the-phong/$run_id"
mkdir -p "$out_dir"

git rev-parse HEAD > "$out_dir/base-commit.txt"
git status --short > "$out_dir/git-status.txt"
cp "$workload" "$out_dir/memory_work.py"

{
  date -Is
  uname -r
  python3 --version
  systemctl --version | head -n 1
  stat -fc %T /sys/fs/cgroup
  cat /sys/fs/cgroup/cgroup.controllers
} > "$out_dir/environment.txt"

echo "$unit" > "$out_dir/unit-name.txt"

# OOM du kien lam lenh nay tra ma khac 0.
run_status=0
sudo systemd-run \
  --unit="$unit" \
  --wait \
  --property=MemoryAccounting=yes \
  --property=MemoryMax=200M \
  --property=MemorySwapMax=0 \
  --property=RuntimeMaxSec=30 \
  /usr/bin/python3 "$workload" \
  --mib 400 --block-mib 10 --hold-seconds 5 \
  > "$out_dir/runner.log" 2>&1 || run_status=$?

echo "$run_status" > "$out_dir/runner-exit-code.txt"

sudo systemctl show "$unit" \
  -p Result -p ExecMainCode -p ExecMainStatus \
  -p MemoryMax -p MemorySwapMax \
  > "$out_dir/unit-result.txt"

sudo journalctl -u "$unit" --no-pager \
  > "$out_dir/journal.log"

result="$(sudo systemctl show "$unit" -p Result --value)"

# Chi don service do script nay tao, sau khi luu bang chung.
sudo systemctl stop "$unit"
sudo systemctl reset-failed "$unit" 2>/dev/null || true

cat "$out_dir/runner.log"
cat "$out_dir/unit-result.txt"
echo "Logs: $out_dir"

if [[ "$result" == "oom-kill" ]]; then
  echo "PASS: systemd confirmed oom-kill."
else
  echo "FAIL: expected oom-kill, got $result." >&2
  exit 1
fi
