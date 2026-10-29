#!/usr/bin/env bash
set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
if (( EUID == 0 )); then
  echo 'Chạy bằng tài khoản điều phối thường, không thêm sudo.' >&2
  exit 2
fi
if (( $# != 1 )); then
  echo 'Usage: bash scripts/run_demo.sh private|group-share|shared-dir|all' >&2
  exit 2
fi
case "$1" in private|group-share|shared-dir|all) ;; *) exit 2 ;; esac
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
exec sudo -- env PATH=/usr/sbin:/usr/bin:/sbin:/bin LC_ALL=C python3 "$here/common/environment.py" launch "$1"
