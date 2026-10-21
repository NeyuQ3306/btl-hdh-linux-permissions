#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C
sudo() { command sudo -n "$@"; }
snapshot() {
  local label=$1
  sudo python3 /home/vuong/btl-hdh-cgroups-v2/tests/manual/peer_state.py > "$RUN_DIR/snapshots/$label.json" || return $?
  printf '\n[%s]\n' "$label" >> "$RUN_DIR/states.txt"
  cat "$RUN_DIR/snapshots/$label.json" >> "$RUN_DIR/states.txt"
}
set -x
sudo true
sudo bash <<'ROOT'
set -euo pipefail
export PATH=/usr/sbin:/usr/bin:/sbin:/bin
umask 077
base=/srv/hdh-permissions-demo
for cmd in getent useradd groupadd usermod passwd stat findmnt install cut id chmod; do
  command -v "$cmd" >/dev/null || { echo "Thiếu $cmd"; exit 1; }
done
[ -d /srv ] && [ ! -L /srv ] || { echo "/srv không hợp lệ"; exit 1; }
[ "$(stat -c %u /srv)" = 0 ] || { echo "/srv phải thuộc root"; exit 1; }
parent_mode=$(stat -c %a /srv)
(( (8#$parent_mode & 0022) == 0 )) || { echo "/srv cho group/other ghi"; exit 1; }
(( (8#$parent_mode & 0001) != 0 )) || { echo "/srv thiếu quyền x cho other"; exit 1; }
case "$(findmnt -n -o FSTYPE -T /srv)" in
  ext4|xfs|btrfs) ;;
  *) echo "Cần đĩa Linux ext4/xfs/btrfs của VM"; exit 1 ;;
esac
[ ! -e "$base" ] && [ ! -L "$base" ] || { echo "Trùng sandbox"; exit 1; }
for name in hdperm_alice hdperm_bob hdperm_outside hdperm_team; do
  for database in passwd group; do
    if getent "$database" "$name" >/dev/null; then
      echo "Trùng $database: $name"; exit 1
    else
      rc=$?
      [ "$rc" = 2 ] || { echo "Không truy vấn được $database"; exit 1; }
    fi
  done
done
[ -x /usr/sbin/nologin ] || { echo "Thiếu nologin"; exit 1; }
# Các thay đổi bắt đầu từ đây, sau khi toàn bộ kiểm tra va chạm đạt.
install -d -o root -g root -m 0755 "$base"
printf '%s\n' 'hdh-permissions-demo:manual-v1' > "$base/.hdperm-manifest"
chmod 0600 "$base/.hdperm-manifest"
groupadd hdperm_team
printf 'group %s %s\n' hdperm_team "$(getent group hdperm_team | cut -d: -f3)" >> "$base/.hdperm-manifest"
for actor in hdperm_alice hdperm_bob hdperm_outside; do
  useradd --no-create-home --user-group --shell /usr/sbin/nologin "$actor"
  passwd --lock "$actor"
  printf 'user %s %s %s\n' "$actor" "$(id -u "$actor")" "$(id -g "$actor")" >> "$base/.hdperm-manifest"
done
usermod -a -G hdperm_team hdperm_alice
usermod -a -G hdperm_team hdperm_bob
install -d -o root -g root -m 0755 "$base/private"
install -d -o root -g hdperm_team -m 2770 "$base/project"
install -d -o root -g hdperm_team -m 0770 "$base/shared"
printf '%s\n' 'complete' >> "$base/.hdperm-manifest"
echo "Đã chuẩn bị nền; tiếp tục kiểm tra bước 4."
ROOT

sudo bash /home/vuong/btl-hdh-cgroups-v2/tests/manual/handoffs/main/scripts/common/verify-week1-env.sh
echo "environment_verify_exit=$?"
for actor in hdperm_alice hdperm_bob hdperm_outside; do
  sudo -u "$actor" -- id
  set +e
  policy=$(sudo -l -U "$actor" 2>&1)
  policy_rc=$?
  set -e
  printf '%s\nsudo_policy_exit=%s\n' "$policy" "$policy_rc"
  [[ "$policy_rc" != 0 && "$policy" == *"not allowed to run sudo"* ]] || exit 2
done
snapshot ENVIRONMENT
# The setup above requires a fresh sandbox. Refuse every peer fixture collision.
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
