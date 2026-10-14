#!/usr/bin/env bash
set -euo pipefail

mode="${1:-baseline}"
iterations="${2:-50000000}"

case "$mode" in
  baseline|50) ;;
  *) echo "Dung: bash scripts/cpu/run_cpu.sh baseline|50 [iterations]"; exit 1 ;;
esac

[[ "$iterations" =~ ^[1-9][0-9]*$ ]] || {
  echo "iterations phai la so nguyen duong"
  exit 1
}

root="$(git rev-parse --show-toplevel)"
cd "$root"
sudo -v

run_id="$(date -u +%Y%m%dT%H%M%S%N)-cpu${mode}-n${iterations}"
out="$root/results/raw/viet/$run_id"
unit="demo-viet-$run_id.service"
mkdir -p "$out"

cleanup() {
  sudo systemctl stop "$unit" >/dev/null 2>&1 || true
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

{
  echo "run_id=$run_id"
  echo "mode=$mode"
  echo "iterations=$iterations"
  echo "unit=$unit"
  echo "commit=$(git rev-parse HEAD)"
  echo "utc=$(date -u --iso-8601=seconds)"
  uname -a
  cat /etc/os-release
  python3 --version
  echo "vcpus=$(nproc)"
  free -h
  echo "git_status:"
  git status --short
  sha256sum workloads/cpu/cpu_work.py
} > "$out/metadata.txt"

cat > "$out/worker.sh" <<'EOF'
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
EOF

properties=(-p CPUAccounting=yes -p CPUWeight=100 -p RuntimeMaxSec=180s)
if [[ "$mode" == "50" ]]; then
  properties+=(-p CPUQuota=50% -p CPUQuotaPeriodSec=100ms)
fi

sudo systemd-run --unit="$unit" --service-type=exec \
  --uid="$(id -un)" "${properties[@]}" \
  /bin/bash "$out/worker.sh" "$root" "$iterations" "$out"

cg="$(sudo systemctl show "$unit" -p ControlGroup --value)"
[[ "$cg" == /* && "$cg" != "/" ]] || {
  echo "Khong lay duoc ControlGroup"
  exit 1
}
echo "control_group=$cg" >> "$out/metadata.txt"

cat "/sys/fs/cgroup$cg/cpu.max" > "$out/cpu.max"
cat "/sys/fs/cgroup$cg/cpu.stat" > "$out/cpu.stat.before"
touch "$out/start"

echo "Dang chay $mode; cho ket qua..."
deadline=$((SECONDS + 140))
while [[ ! -s "$out/exit-code.txt" ]]; do
  if (( SECONDS >= deadline )); then
    echo "Qua thoi gian cho; xem log trong $out"
    exit 1
  fi
  sleep 0.2
done

cat "/sys/fs/cgroup$cg/cpu.stat" > "$out/cpu.stat.after"
cat "$out/workload.log"
echo "cpu.max:"
cat "$out/cpu.max"
echo "cpu.stat sau khi chay:"
cat "$out/cpu.stat.after"
echo "Da luu: $out"
exit "$(cat "$out/exit-code.txt")"