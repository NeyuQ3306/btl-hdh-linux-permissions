#!/usr/bin/env bash
# W2-P: run as the normal coordinator, never as root.
set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
exec python3 "$here/scenario.py" "$@"
