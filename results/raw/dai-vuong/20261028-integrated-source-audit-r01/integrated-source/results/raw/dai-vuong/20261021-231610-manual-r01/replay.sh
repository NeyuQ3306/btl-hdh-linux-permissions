#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
sudo() { command sudo -n "$@"; }
check_policy() {
  local actor=$1 policy policy_rc
  # sudo versions differ in -l's return code for an explicitly denied target.
  # Accept only a complete denial message, never exit status alone.
  set +x
  if policy=$(sudo -l -U "$actor" 2>&1); then policy_rc=0; else policy_rc=$?; fi
  set -x
  printf '%s\nsudo_policy_exit=%s\n' "$policy" "$policy_rc"
  (( policy_rc == 0 || policy_rc == 1 )) || return 2
  [[ "$policy" =~ ^User\ ${actor}\ is\ not\ allowed\ to\ run\ sudo\ on\ [^[:space:]]+\.$ ]] || return 2
}
snapshot() {
  local label=$1
  sudo python3 /home/vuong/btl-hdh-cgroups-v2/tests/manual/peer_state.py > "$RUN_DIR/snapshots/$label.json" || return $?
  printf '\n[%s]\n' "$label" >> "$RUN_DIR/states.txt"
  cat "$RUN_DIR/snapshots/$label.json" >> "$RUN_DIR/states.txt"
}
set -x
sudo true

printf "Reuse existing marked W1-Q environment; do not create accounts.\n"

sudo bash /home/vuong/btl-hdh-cgroups-v2/tests/manual/handoffs/main/scripts/common/verify-week1-env.sh
echo "environment_verify_exit=$?"
for actor in hdperm_alice hdperm_bob hdperm_outside; do
  sudo -u "$actor" -- id
  check_policy "$actor"
done
snapshot ENVIRONMENT
# New and resumed environments both require an untouched peer fixture set.
for name in private/secret.txt project/report.txt project/bob-new.txt project/bob-umask0022.txt shared/traversal shared/alice.txt shared/alice-renamed.txt shared/bob.txt shared/bob-renamed.txt; do
  sudo test ! -e "/srv/hdh-permissions-demo/$name"
  sudo test ! -L "/srv/hdh-permissions-demo/$name"
done

set -e
sudo bash <<'ROOT'
set -euo pipefail
file=/srv/hdh-permissions-demo/private/secret.txt
[ ! -e "$file" ] && [ ! -L "$file" ] || {
  echo "secret.txt da ton tai; dung de kiem tra"
  exit 1
}
install -o hdperm_alice -g hdperm_alice -m 0600 /dev/null "$file"
ROOT

printf "\n===== P01 =====\n"
snapshot P01-entry
set +e
sudo -u hdperm_alice -- id || exit 2
sudo -u hdperm_bob -- id || exit 2
sudo -u hdperm_outside -- id || exit 2
sudo -u hdperm_alice -- id
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/private/secret.txt
sudo -u hdperm_alice -- bash -c 'printf "Du lieu bi mat cua Alice\n" >> /srv/hdh-permissions-demo/private/secret.txt'
echo "write_exit=$?"
sudo -u hdperm_alice -- cat /srv/hdh-permissions-demo/private/secret.txt
echo "read_exit=$?"
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/private/secret.txt

snapshot P01-block1 || exit 2
set -e
snapshot P01-after

printf "\n===== P02 =====\n"
snapshot P02-entry
set +e
sudo -u hdperm_alice -- id || exit 2
sudo -u hdperm_bob -- id || exit 2
sudo -u hdperm_outside -- id || exit 2
sudo -u hdperm_bob -- id
sudo -u hdperm_bob -- test -x /srv/hdh-permissions-demo/private
echo "parent_traverse_exit=$?"
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/private/secret.txt
before_hash=$(sudo -u hdperm_alice -- sha256sum /srv/hdh-permissions-demo/private/secret.txt)
printf 'before_hash=%s\n' "$before_hash"

sudo -u hdperm_bob -- cat /srv/hdh-permissions-demo/private/secret.txt
echo "bob_read_exit=$?"
sudo -u hdperm_bob -- bash -c 'printf "Bob ghi them\n" >> /srv/hdh-permissions-demo/private/secret.txt'
echo "bob_write_exit=$?"

after_hash=$(sudo -u hdperm_alice -- sha256sum /srv/hdh-permissions-demo/private/secret.txt)
printf 'after_hash=%s\n' "$after_hash"
test "$before_hash" = "$after_hash"
echo "content_unchanged_exit=$?"
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/private/secret.txt

snapshot P02-block1 || exit 2
set -e
snapshot P02-after

printf "\n===== P03 =====\n"
snapshot P03-entry
set +e
sudo -u hdperm_alice -- id || exit 2
sudo -u hdperm_bob -- id || exit 2
sudo -u hdperm_outside -- id || exit 2
sudo chgrp hdperm_team /srv/hdh-permissions-demo/private/secret.txt
sudo chmod 0640 /srv/hdh-permissions-demo/private/secret.txt
sudo -u hdperm_bob -- id
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/private/secret.txt
sudo -u hdperm_bob -- cat /srv/hdh-permissions-demo/private/secret.txt
echo "bob_read_exit=$?"
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/private/secret.txt

snapshot P03-block1 || exit 2
set -e
snapshot P03-after

printf "\n===== P04 =====\n"
snapshot P04-entry
set +e
sudo -u hdperm_alice -- id || exit 2
sudo -u hdperm_bob -- id || exit 2
sudo -u hdperm_outside -- id || exit 2
sudo -u hdperm_bob -- id
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/private/secret.txt
before_hash=$(sudo -u hdperm_alice -- sha256sum /srv/hdh-permissions-demo/private/secret.txt)
printf 'before_hash=%s\n' "$before_hash"

sudo -u hdperm_bob -- bash -c 'printf "Bob ghi them\n" >> /srv/hdh-permissions-demo/private/secret.txt'
echo "bob_write_exit=$?"

after_hash=$(sudo -u hdperm_alice -- sha256sum /srv/hdh-permissions-demo/private/secret.txt)
printf 'after_hash=%s\n' "$after_hash"
test "$before_hash" = "$after_hash"
echo "content_unchanged_exit=$?"
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/private/secret.txt

snapshot P04-block1 || exit 2
set -e
snapshot P04-after

set -e
sudo bash <<'ROOT'
set -euo pipefail
file=/srv/hdh-permissions-demo/project/report.txt
[ ! -e "$file" ] && [ ! -L "$file" ] || {
  echo "report.txt da ton tai; dung de kiem tra"
  exit 1
}
install -o hdperm_alice -g hdperm_team -m 0660 /dev/null "$file"
ROOT

sudo -u hdperm_alice -- bash -c 'printf "Bao cao cua nhom\n" > /srv/hdh-permissions-demo/project/report.txt'
echo "fixture_write_exit=$?"

printf "\n===== G01 =====\n"
snapshot G01-entry
set +e
sudo -u hdperm_alice -- id || exit 2
sudo -u hdperm_bob -- id || exit 2
sudo -u hdperm_outside -- id || exit 2
sudo -u hdperm_bob -- id
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project
sudo -u hdperm_bob -- stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project/report.txt

sudo -u hdperm_bob -- cat /srv/hdh-permissions-demo/project/report.txt
echo "bob_read_exit=$?"
sudo -u hdperm_bob -- bash -c 'printf "Bob da cap nhat\n" >> /srv/hdh-permissions-demo/project/report.txt'
echo "bob_write_exit=$?"

sudo -u hdperm_bob -- cat /srv/hdh-permissions-demo/project/report.txt
sudo -u hdperm_bob -- stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project/report.txt

snapshot G01-block1 || exit 2
set -e
snapshot G01-after

printf "\n===== G02 =====\n"
snapshot G02-entry
set +e
sudo -u hdperm_alice -- id || exit 2
sudo -u hdperm_bob -- id || exit 2
sudo -u hdperm_outside -- id || exit 2
sudo -u hdperm_outside -- id
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project
sudo -u hdperm_bob -- stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project/report.txt
before_hash=$(sudo -u hdperm_bob -- sha256sum /srv/hdh-permissions-demo/project/report.txt)
printf 'before_hash=%s\n' "$before_hash"

sudo -u hdperm_outside -- bash -c 'cd /srv/hdh-permissions-demo/project'
echo "outside_cd_exit=$?"
sudo -u hdperm_outside -- cat /srv/hdh-permissions-demo/project/report.txt
echo "outside_read_exit=$?"

after_hash=$(sudo -u hdperm_bob -- sha256sum /srv/hdh-permissions-demo/project/report.txt)
printf 'after_hash=%s\n' "$after_hash"
test "$before_hash" = "$after_hash"
echo "content_unchanged_exit=$?"
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project
sudo -u hdperm_bob -- stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project/report.txt

snapshot G02-block1 || exit 2
set -e
snapshot G02-after

printf "\n===== G03 =====\n"
snapshot G03-entry
set +e
sudo -u hdperm_alice -- id || exit 2
sudo -u hdperm_bob -- id || exit 2
sudo -u hdperm_outside -- id || exit 2
sudo -u hdperm_bob -- id
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project

sudo -u hdperm_bob -- bash -c '
  set -o noclobber
  umask 0002
  printf "umask="; umask
  printf "Tep moi cua Bob\n" > /srv/hdh-permissions-demo/project/bob-new.txt
'
echo "bob_create_exit=$?"

sudo -u hdperm_bob -- stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project/bob-new.txt
sudo -u hdperm_bob -- cat /srv/hdh-permissions-demo/project/bob-new.txt
stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project

snapshot G03-block1 || exit 2
set -e
snapshot G03-after
set -e
sudo -u hdperm_bob -- bash -c '
  set -o noclobber
  umask 0022
  printf "umask="; umask
  printf "Tep doi chieu\n" > /srv/hdh-permissions-demo/project/bob-umask0022.txt
'
echo "create_exit=$?"
sudo -u hdperm_bob -- stat -c '%a %U %G %n' /srv/hdh-permissions-demo/project/bob-umask0022.txt

snapshot G03-umask0022

printf "\n===== D01 =====\n"
snapshot D01-entry
set -e
sudo install -d -o root -g hdperm_team -m 0770 /srv/hdh-permissions-demo/shared/traversal
sudo -u hdperm_alice -- bash -c 'umask 022; printf "D01: readable file\n" > /srv/hdh-permissions-demo/shared/traversal/readme.txt'
sudo chmod 0644 /srv/hdh-permissions-demo/shared/traversal/readme.txt
sudo stat -c '%A %a %U:%G %n' /srv/hdh-permissions-demo/shared/traversal/readme.txt

snapshot D01-prepared
set +e
sudo -u hdperm_alice -- id || exit 2
sudo -u hdperm_bob -- id || exit 2
sudo -u hdperm_outside -- id || exit 2
sudo chmod 0760 /srv/hdh-permissions-demo/shared/traversal
sudo -u hdperm_bob -- cat /srv/hdh-permissions-demo/shared/traversal/readme.txt
rc=$?
printf 'D01 without x: exit_code=%s\n' "$rc"

snapshot D01-block1 || exit 2
sudo chmod 0770 /srv/hdh-permissions-demo/shared/traversal
sudo -u hdperm_bob -- cat /srv/hdh-permissions-demo/shared/traversal/readme.txt
rc=$?
printf 'D01 with x: exit_code=%s\n' "$rc"

snapshot D01-block2 || exit 2
set -e
snapshot D01-after

printf "\n===== D02 =====\n"
snapshot D02-entry
set -e
sudo chmod 0770 /srv/hdh-permissions-demo/shared
sudo -u hdperm_alice -- bash -c 'umask 022; printf "Alice fixture v1\n" > /srv/hdh-permissions-demo/shared/alice.txt'
sudo chmod 0644 /srv/hdh-permissions-demo/shared/alice.txt
sudo stat -c '%A %a %U:%G %n' /srv/hdh-permissions-demo/shared /srv/hdh-permissions-demo/shared/alice.txt

snapshot D02-prepared
set +e
sudo -u hdperm_alice -- id || exit 2
sudo -u hdperm_bob -- id || exit 2
sudo -u hdperm_outside -- id || exit 2
sudo -u hdperm_bob -- rm -f -- /srv/hdh-permissions-demo/shared/alice.txt
rc=$?
printf 'D02 rm: exit_code=%s\n' "$rc"
sudo test ! -e /srv/hdh-permissions-demo/shared/alice.txt
rc=$?
printf 'D02 file absent: exit_code=%s\n' "$rc"

snapshot D02-block1 || exit 2
set -e
snapshot D02-after

printf "\n===== D03 =====\n"
snapshot D03-entry
set -e
sudo -u hdperm_alice -- bash -c 'umask 022; printf "Alice fixture v1\n" > /srv/hdh-permissions-demo/shared/alice.txt'
sudo chmod 0644 /srv/hdh-permissions-demo/shared/alice.txt
sudo chmod 1770 /srv/hdh-permissions-demo/shared
sudo stat -c '%A %a %U:%G %n' /srv/hdh-permissions-demo/shared /srv/hdh-permissions-demo/shared/alice.txt
sudo sha256sum /srv/hdh-permissions-demo/shared/alice.txt | tee "$RUN_DIR/D03-before.sha256"

snapshot D03-prepared
set +e
sudo -u hdperm_alice -- id || exit 2
sudo -u hdperm_bob -- id || exit 2
sudo -u hdperm_outside -- id || exit 2
sudo -u hdperm_bob -- rm -f -- /srv/hdh-permissions-demo/shared/alice.txt
rc=$?
printf 'D03 rm: exit_code=%s\n' "$rc"
sudo -u hdperm_bob -- mv -n -- /srv/hdh-permissions-demo/shared/alice.txt /srv/hdh-permissions-demo/shared/alice-renamed.txt
rc=$?
printf 'D03 mv: exit_code=%s\n' "$rc"

snapshot D03-block1 || exit 2
sudo test -f /srv/hdh-permissions-demo/shared/alice.txt
echo "D03 original exists: exit_code=$?"
sudo test ! -e /srv/hdh-permissions-demo/shared/alice-renamed.txt
echo "D03 renamed absent: exit_code=$?"
sudo sha256sum -c "$RUN_DIR/D03-before.sha256"
echo "D03 content unchanged: exit_code=$?"

snapshot D03-block2 || exit 2
set -e
snapshot D03-after

printf "\n===== D04 =====\n"
snapshot D04-entry
set +e
sudo -u hdperm_alice -- id || exit 2
sudo -u hdperm_bob -- id || exit 2
sudo -u hdperm_outside -- id || exit 2
sudo -u hdperm_bob -- bash -c 'umask 022; printf "Bob own file\n" > /srv/hdh-permissions-demo/shared/bob.txt'
echo "D04 create: exit_code=$?"
sudo stat -c '%A %a %U:%G %n' /srv/hdh-permissions-demo/shared/bob.txt
sudo -u hdperm_bob -- mv -n -- /srv/hdh-permissions-demo/shared/bob.txt /srv/hdh-permissions-demo/shared/bob-renamed.txt
echo "D04 rename: exit_code=$?"
sudo stat -c '%A %a %U:%G %n' /srv/hdh-permissions-demo/shared/bob-renamed.txt
sudo -u hdperm_bob -- rm -- /srv/hdh-permissions-demo/shared/bob-renamed.txt
echo "D04 delete: exit_code=$?"

snapshot D04-block1 || exit 2
sudo test ! -e /srv/hdh-permissions-demo/shared/bob.txt
echo "D04 old name absent: exit_code=$?"
sudo test ! -e /srv/hdh-permissions-demo/shared/bob-renamed.txt
echo "D04 new name absent: exit_code=$?"
sudo sha256sum -c "$RUN_DIR/D03-before.sha256"
echo "D04 Alice content preserved: exit_code=$?"

snapshot D04-block2 || exit 2
set -e
snapshot D04-after

printf "Peer manual replay finished; reviewer must classify results.\n"
