#!/usr/bin/env bash
set -euo pipefail
script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"
case "${1:---help}" in
  check)
    if (( $# != 1 )); then
      echo 'Lỗi: check không nhận tham số.' >&2
      exit 2
    fi
    exec bash "$script_dir/common/check_limits.sh"
    ;;
  cpu|memory)
    exec python3 "$script_dir/common/run_experiment.py" "$@"
    ;;
  -h|--help)
    if (( $# > 1 )); then exit 2; fi
    cat <<'HELP'
Chạy bằng tài khoản thường trong Ubuntu VM, không thêm sudo trước launcher.
  bash scripts/run_demo.sh check
  bash scripts/run_demo.sh cpu baseline [--iterations 50000000]
  bash scripts/run_demo.sh cpu 50 [--iterations 50000000]
  bash scripts/run_demo.sh memory baseline [--mib 400]
  bash scripts/run_demo.sh memory 200 [--mib 400]
Thêm --help sau cpu/memory để xem tùy chọn.
Thêm --plan để xem cấu hình, không tạo service hoặc chạy tải.
HELP
    ;;
  *) echo "Lệnh không hợp lệ: $1" >&2; exit 2 ;;
esac
