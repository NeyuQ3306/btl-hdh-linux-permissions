#!/usr/bin/env bash
# Read-only baseline checks, before any scenario changes directory modes.
set -uo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
if (( EUID != 0 )); then
  echo "Run: sudo bash scripts/common/verify-week1-env.sh" >&2
  exit 2
fi
for cmd in stat id getent passwd sudo findmnt cat cut; do
  command -v "$cmd" >/dev/null || { echo "Missing: $cmd" >&2; exit 2; }
done
failed=0
check() {
  local label=$1
  shift
  if "$@"; then
    printf 'OK %s\n' "$label"
  else
    printf 'FAIL %s\n' "$label"
    failed=1
  fi
}
base=/srv/hdh-permissions-demo
# Reject unsafe ancestors before inspecting anything below them.
for path in /srv "$base"; do
  if [[ ! -d "$path" || -L "$path" ]]; then
    echo "FAIL unsafe/missing directory: $path"
    exit 1
  fi
  mode=$(stat -c %a "$path") || exit 1
  if [[ $(stat -c %u "$path") != 0 ]] || (( (8#$mode & 0022) != 0 )); then
    echo "FAIL root ownership / writable ancestor: $path"
    exit 1
  fi
done
fs=$(findmnt -n -o FSTYPE -T "$base") || exit 1
case "$fs" in
  ext4|xfs|btrfs) echo "OK filesystem=$fs" ;;
  *) echo "FAIL unsupported filesystem=$fs"; failed=1 ;;
esac
check "sandbox root:root 755" test "$(stat -c '%U:%G:%a' "$base")" = root:root:755
marker="$base/.hdperm-manifest"
if [[ ! -f "$marker" || -L "$marker" ]] || [[ $(stat -c '%u:%g:%a:%h' "$marker") != 0:0:600:1 ]]; then
  echo "FAIL manifest missing/unsafe"
  exit 1
fi
mapfile -t manifest < "$marker"
check "manifest version" test "${manifest[0]-}" = hdh-permissions-demo:manual-v1
check "manifest complete" test "${manifest[5]-}" = complete
check "manifest line count" test "${#manifest[@]}" = 6
team_gid=$(getent group hdperm_team | cut -d: -f3)
check "team exists" test -n "$team_gid"
check "manifest team" test "${manifest[1]-}" = "group hdperm_team $team_gid"
index=2
for actor in hdperm_alice hdperm_bob hdperm_outside; do
  if ! id "$actor"; then
    echo "FAIL missing user $actor"; failed=1; index=$((index + 1)); continue
  fi
  uid=$(id -u "$actor")
  gid=$(id -g "$actor")
  check "$actor non-root" test "$uid" -ne 0
  check "$actor manifest" test "${manifest[$index]-}" = "user $actor $uid $gid"
  index=$((index + 1))
  entry=$(getent passwd "$actor")
  check "$actor nologin" test "${entry##*:}" = /usr/sbin/nologin
  lock=$(passwd -S "$actor") || { failed=1; continue; }
  read -r _ lock_state _ <<< "$lock"
  check "$actor password locked" test "$lock_state" = L
  groups=" $(id -nG "$actor") "
  if [[ "$actor" = hdperm_outside ]]; then
    check "$actor outside team" test "${groups/ hdperm_team /}" = "$groups"
  else
    check "$actor in team" test "${groups/ hdperm_team /}" != "$groups"
  fi
  for privileged in root sudo admin wheel; do
    check "$actor outside $privileged" test "${groups/ $privileged /}" = "$groups"
  done
  check "$actor fresh identity" sudo -u "$actor" -- id
  check "$actor traverses sandbox" sudo -u "$actor" -- test -x "$base"
  check "$actor traverses private" sudo -u "$actor" -- test -x "$base/private"
done
for spec in private:root:root:755 project:root:hdperm_team:2770 shared:root:hdperm_team:770; do
  name=${spec%%:*}
  expected=${spec#*:}
  path="$base/$name"
  if [[ ! -d "$path" || -L "$path" ]]; then
    echo "FAIL missing/symlink: $path"; failed=1; continue
  fi
  check "$name owner/group/mode" test "$(stat -c '%U:%G:%a' "$path")" = "$expected"
done
echo "Baseline only. Review sudo -l -U for each account separately; P/G/D not tested."
exit "$failed"
