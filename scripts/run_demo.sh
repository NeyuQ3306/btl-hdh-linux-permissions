#!/usr/bin/env bash
set -euo pipefail

# Xác định thư mục script để chạy được từ mọi vị trí.
script_dir="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)"

show_help() {
  cat <<'EOF'
Cách dùng:
  bash scripts/run_demo.sh check
  bash scripts/run_demo.sh --help

Lệnh:
  check   Kiểm tra cấu hình CPU/RAM và tự dọn service.

CPU và RAM workload sẽ được tích hợp sau khi chốt giao diện.
EOF
}

if (( $# > 1 )); then
  echo "Lỗi: Chỉ nhận một lệnh." >&2
  show_help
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
    echo "Lỗi: Lệnh không hợp lệ: $1" >&2
    show_help
    exit 2
    ;;
esac