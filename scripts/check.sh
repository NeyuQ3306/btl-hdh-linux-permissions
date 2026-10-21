#!/usr/bin/env bash
set -euo pipefail
printf 'Kernel: '; uname -sr
printf 'Current user: '; id
missing=0
for cmd in bash chmod chown chgrp stat id getent sudo useradd groupadd usermod; do
  if command -v "$cmd" >/dev/null 2>&1; then
    printf 'OK %s\n' "$cmd"
  else
    printf 'MISSING %s\n' "$cmd"
    missing=1
  fi
done
printf 'Read-only check: no users, groups or permissions were changed.\n'
exit "$missing"
