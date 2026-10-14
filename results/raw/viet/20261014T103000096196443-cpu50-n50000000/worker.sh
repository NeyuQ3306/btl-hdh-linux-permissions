#!/usr/bin/env bash
root="$1"
iterations="$2"
out="$3"

while [[ ! -f "$out/start" ]]; do
  sleep 0.1
done

python3 "$root/workloads/cpu/cpu_work.py" \
  --iterations "$iterations" > "$out/workload.log" 2>&1
rc=$?
echo "$rc" > "$out/exit-code.txt"

# Giu cgroup de bo thu ben ngoai doc thong ke.
sleep 60
exit "$rc"
