#!/usr/bin/env bash
# W2-V: normal coordinator; sudo is used inside the worker only.
set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
here=$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)
exec python3 "$here/scenario.py" private "$@"
