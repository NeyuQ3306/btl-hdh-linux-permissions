#!/usr/bin/env bash
set -euo pipefail

# Không phụ thuộc thư mục hiện tại của người gọi.
script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<'EOF'
Cách dùng:
  bash scripts/run_demo.sh check
  bash scripts/run_demo.sh --help

check: Kiểm tra CPU 50%, RAM 200 MiB, swap 0 và dừng service tạm.
Chạy bằng tài khoản thường trong Ubuntu VM có systemd/cgroups v2.
PASS chỉ xác nhận cấu hình, chưa chứng minh throttling hoặc OOM.
CPU/RAM và collector đang chờ chốt giao diện; xem README.md.
EOF
}

if (( $# > 1 )); then
  echo "Lỗi: Chỉ nhận một lệnh." >&2
  show_help >&2
  exit 2
fi

case "${1:---help}" in
  check)
    exec bash "$script_dir/common/check_limits.sh"
    ;;
  -h|--help)
    show_help
    ;;
  *)
    echo "Lỗi: Lệnh chưa được hỗ trợ: $1" >&2
    show_help >&2
    exit 2
    ;;
esac
