#!/usr/bin/env bash
set -euo pipefail
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
cd "$here"
sha256sum --check PACKAGE-SHA256SUMS
export PYTHONDONTWRITEBYTECODE=1
exec python3 "$here/run.py" "$@"
