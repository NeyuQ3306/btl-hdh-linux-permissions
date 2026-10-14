#!/usr/bin/env bash
set -euo pipefail

# Chạy bằng tài khoản thường; sudo chỉ dùng để quản lý service.
if (( EUID == 0 )); then
  echo "Hãy chạy bằng: bash scripts/common/check_limits.sh"
  exit 1
fi

sudo -v
unit="cg-demo-check-$(date +%s)-$$.service"

# Dừng đúng service của lần kiểm tra, kể cả khi lỗi hoặc Ctrl+C.
cleanup() {
  sudo systemctl stop "$unit"
}
trap cleanup EXIT
trap 'exit 130' INT
trap 'exit 143' TERM

sudo systemd-run --unit="$unit" --uid="$(id -un)" \
  -p Type=exec \
  -p CPUQuota=50% \
  -p MemoryMax=200M \
  -p MemorySwapMax=0 \
  /usr/bin/sleep 60

cg=$(systemctl show "$unit" -p ControlGroup --value)
if [[ -z "$cg" || "$cg" == "/" ]]; then
  echo "FAIL: Không lấy được cgroup riêng của service."
  exit 1
fi

# Đọc cấu hình thực tế từ cgroup do systemd tạo.
base="/sys/fs/cgroup$cg"
read -r quota period < "$base/cpu.max"
memory=$(cat "$base/memory.max")
swap=$(cat "$base/memory.swap.max")

echo "Cgroup: $cg"
echo "CPU: $quota / $period"
echo "RAM: $memory bytes"
echo "Swap: $swap bytes"

if [[ "$quota" != "max" ]] \
  && (( quota * 2 == period )) \
  && [[ "$memory" == "209715200" && "$swap" == "0" ]]; then
  echo "PASS: Cấu hình CPU 50%, RAM 200 MiB, swap 0."
else
  echo "FAIL: Cấu hình thực tế không khớp."
  exit 1
fi